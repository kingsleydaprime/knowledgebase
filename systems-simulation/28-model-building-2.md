---
id: 0840aca6-111f-4627-a6d0-32a2cd433436
---

# Model Building 2: The Production Control Case

**The production control case is a packaging line feeding a warehouse, taken through model-building steps 1 and 2: the assumptions, the logic and the performance questions.**

## Before you start
<!-- bite: adc482c5-e8af-481d-ad3b-e4f5b78666a3 -->

You should have read [[systems-simulation/27-model-building-1|27 — Model Building 1]].

After this lesson you will be able to:

1. follow the guidelines for collecting data well;
2. list a system's inputs, mark each deterministic or stochastic, and state its logic;
3. explain how production, inventory and demand affect each other, and why variability matters.

## What the production control case is
<!-- bite: bd7ee586-4c70-4286-926b-46ff22586489 -->

[[systems-simulation/27-model-building-1|Lesson 27]] named the eight steps. But how do you list a system's assumptions before building it? Watch steps 1 and 2 on a real case. It's a classic case, very close in style to the exam's manufacturing question, so learn its shape: the assumptions table, the logic, and the performance questions. First, a short set of rules for collecting the data.

## Think of it like this
<!-- bite: 51d05754-919b-4b94-a438-b6dd04d6edb8 -->

Think of a home pantry for a big family. Some things are fixed rules: the shelf holds $500$ tins at most, and you start a big shop once it falls to $150$. Other things are luck: how often the family eats, how big each meal is, and the occasional broken tin opener. A good stocking plan separates the rules from the luck, then watches the shelf level bounce between them.

That separation — deterministic rules from stochastic inputs — is the whole case in this lesson. **Where the analogy stops working.** A pantry shelf empties only when someone cooks, while this warehouse also loses stock to machines breaking down mid‑batch, so timing, not just totals, decides whether a customer is served.

## Terms used in the production control case
<!-- bite: eea2d901-2af4-4dfe-b6e5-f18aae2c1e10 -->

1. **Input data:** This is the raw material the model needs, such as arrival and service times, as opposed to performance data.
2. **Performance data:** This is an output the model must predict, such as waiting times or service level, used to check the model.
3. **Homogeneous data:** This is data from the same conditions, safe to merge into one sample, unlike a Monday rush merged with a quiet Sunday.
4. **Deterministic input:** This is a fixed number in the model, such as a batch size of $5$ or a target stock of $500$.

## Terms used in the production control case: stock and service
<!-- bite: ee053c36-3371-4913-b201-910b8690d32f -->

5. **Stochastic input:** This is a random input with a distribution, such as demand uniform between $50$ and $100$.
6. **Service level:** This is the percentage of customers whose demand is fully met.
7. **Restart level $r$:** This is the stock level, $150$ here, at which blocked production starts again.

## Collecting data well
<!-- bite: d6700d93-5f06-4b0d-9d44-af0997e08eee -->

1. **Plan ahead,** and practise with a trial observing session.
2. **Watch for unusual circumstances** and check accuracy. Analyse the data as you collect it, so mistakes are caught early.
3. **Combine only homogeneous data:** merge samples only if they come from the same conditions. Monday's rush and Sunday's quiet don't belong in one sample.
4. **Check for relationships** and correlation between variables.
5. **Collect input data, not performance data.** You need the raw arrival and service times, not the waiting times they produce, because waiting time is what the model has to predict.

## Worked example 1: the case table, and what each input averages
<!-- bite: 66267a15-b1dd-4e66-8f84-f4be24655b46 -->

**Formula.** For a uniform input between $a$ and $b$, the mean is $(a + b)/2$. Deterministic entries need no formula: they are constants.

**Knowns:** the table below. **Want:** each stochastic input marked, and its mean $=?$

## Worked example 1 continued: means off the table
<!-- bite: 665d7d7c-164f-4cc3-96e0-6fb27672ed4c -->

A packaging and warehousing process. Product is filled and sealed, units go into boxes with stickers, and boxes go to the warehouse to meet customer demand.

| Part of the system | Assumption | Kind |
| --- | --- | --- |
| Raw materials | Always enough; the process never starves | Deterministic |
| Batch size | 5 units per batch | Deterministic |
| Processing time | Uniform between 10 and 20 minutes per unit | Stochastic |
| Time between failures | Exponential, mean 200 minutes | Stochastic |
| Repair time | Normal, mean 90, standard deviation 45 minutes | Stochastic |
| Warehouse capacity | Target level R = 500 units | Deterministic |
| Restart level | Reorder point r = 150 units | Deterministic |
| Customer inter-arrival time | Uniform between 3 and 7 hours | Stochastic |
| Demand size | Uniform between 50 and 100 units | Stochastic |

## Seeing worked example 1
<!-- bite: 57e919a9-0f21-4168-8adc-a925eb1abde2 -->

![Means of the stochastic inputs in the production control case: processing uniform 10 to 20 minutes per unit averages 15, customer inter-arrival uniform 3 to 7 hours averages 5 hours, demand uniform 50 to 100 averages 75 units, time between failures exponential mean 200 minutes, and repair normal 90 plus or minus 45 minutes.](images/ss-26-input-means.svg)

**Put in the values from the table:** processing $(10 + 20)/2 = \mathbf{15}$ minutes per unit; customer gap $(3 + 7)/2 = \mathbf{5}$ hours; demand $(50 + 100)/2 = \mathbf{75}$ units. Failures are exponential with mean $200$ minutes and repairs normal with mean $90$, standard deviation $45$ — and $0$ sits $(90 - 0)/45 = 2$ standard deviations below the repair mean, the assumption defended later in this lesson. Batch size $5$, target $R = 500$ and restart $r = 150$ are deterministic constants.

## How the logic works
<!-- bite: 1f4eaddc-50bb-4331-b178-983533826c36 -->

1. Production runs until the warehouse holds 500 units. Then the process is **blocked** and sits idle.
2. It restarts with a new batch once stock falls to 150.
3. Idle time isn't wasted: the machine can be given to another product outside the model.
4. When a customer arrives, stock is checked at once. If there is enough, the demand is met in full. If not, depending on the **loss policy**, either the available part is sold and the rest lost, or the whole order is lost.

![A flowchart of the production control logic: production adds batches to the warehouse until stock reaches 500, when production is blocked until stock falls to 150; a customer arrival checks whether stock covers the demand and is either served in full or partly served or lost.](images/ss-production-control.svg)

## The performance questions
<!-- bite: 22abbab9-b325-498f-89eb-06fce89daa1c -->

1. Can we improve the **customer service level**, the percentage of customers whose demand is fully met?
2. Is the machine under- or over-used? (**machine utilisation**)
3. Is maintenance adequate? (**downtime probabilities**)
4. What is the trade-off between **inventory level** and customer service level?

## Worked example 2: stock falling to the restart point
<!-- bite: acb8ef0b-80b9-4173-8a5f-a606492269e2 -->

**Formula.** Stock after a demand is stock before minus demand served, until production refills in batches of $5$ up to the target $R = 500$; production is blocked while stock is above $r = 150$ after starting full.

**Knowns:** stock starts blocked at $500$; demands arrive in sizes $80$, $200$, $100$ with no production meanwhile. **Want:** the stock path and the refill count $=?$

## Worked example 2 continued: 500 down to 120, then 76 batches
<!-- bite: 60d4f2c4-f337-45da-a36f-1072b355ef06 -->

**Put in the values:** $500 - 80 = \mathbf{420}$; $420 - 200 = \mathbf{220}$; $220 - 100 = \mathbf{120}$.

Production stayed blocked through the first two demands, then the third took stock to $120 \le 150$, restarting production. Refilling to target takes $(500 - 120)/5 = \mathbf{76}$ batches of $5$.

## Seeing worked example 2
<!-- bite: b3c8f961-70c2-4fb7-8722-c9d948709db5 -->

![Warehouse stock traced through three customer demands of 80, 200 and 100 units from a full 500: stock falls 500 to 420 to 220 to 120, crossing the restart level 150 at the third demand, then production refills 76 batches of 5 back to the target 500.](images/ss-26-stock-trace.svg)

## How the parts affect each other
<!-- bite: ba7b4da9-912e-4dc3-b935-9678feb329d8 -->

Production rate fills the warehouse; demand drains it.

1. If production is slow or the machine breaks down, stock falls and customers are lost, so service level drops.
2. If production is fast and demand is slow, stock reaches 500 and the process blocks, so utilisation drops.
3. **Variability makes it worse.** A breakdown at the same time as a big order causes a stock-out even when average production is enough.

That last point is why you simulate instead of using averages: the trouble comes from bad timing, and averages can't see timing.

## Worked example 3: a service level from four demands
<!-- bite: 28bd153f-0d0b-4d92-a18d-2c054ba3e832 -->

**Formula.** Served $= \min(\text{stock}, \text{demand})$ under the part‑served loss policy, and service level $=$ fully met customers $/$ all customers.

**Knowns:** stock $150$ when four customers demand $60$, $80$, $50$, $40$ in that order, and no production intervenes. **Want:** who is fully met, and the service level $=?$

## Worked example 3 continued: two full, one part, one nothing
<!-- bite: f9204ab5-2f07-47ad-b285-a0d90c4f35e6 -->

**Put in the values:** demand $60$ served in full, stock $90$; demand $80$ served in full, stock $10$; demand $50$ served $10$ with the rest lost, stock $0$; demand $40$ served $0$.

Fully met: $2$ of $4$, a service level of $2/4 = \mathbf{50\%}$ — under the whole‑order‑lost policy the third customer would also count unmet, but the level is the same $50\%$ here.

## Seeing worked example 3
<!-- bite: fed327fb-3e80-4c09-ae5c-0f841b1ca5b1 -->

![Service level traced from stock 150 under the part-served loss policy: demands 60 and 80 are met in full, demand 50 gets only the last 10 units, demand 40 gets nothing, so 2 of 4 customers are fully met, a service level of 50 percent.](images/ss-26-service-level.svg)

## An assumption to defend
<!-- bite: b6440442-c9de-41ec-a3f9-75430addf937 -->

A normal repair time with mean 90 and standard deviation 45 can, in theory, produce negative values, since 0 is only two standard deviations below the mean. In a real model you would **truncate it at zero**, or use a distribution that can't go negative, such as lognormal. It is a good example of an assumption you should state and defend in an exam answer.

## Common pitfalls
<!-- bite: d430a619-e178-4621-96b5-f1e54ec4f717 -->

1. **Recording waiting times as inputs.** Collect arrival and service times; waits are outputs.
2. **Merging data from different conditions.** Check the samples are homogeneous first.
3. **Using averages only.** The case's problems come from variability, not from the averages.
4. **Recording batch counts as processing times.** The table's $10$–$20$ minutes is per unit; a batch of $5$ is five such times, not one.
5. **Forgetting production is blocked above 500.** Refill arithmetic starts from the restart at $150$, not from empty stock.
6. **Counting a part-served customer as fully met.** Service level counts only demands met in full (worked example 3), under whichever loss policy is stated.

Step 2 said "make assumptions about the distributions". Next part asks how you choose them properly from data: input analysis.

## Limits: the table is a teaching case, not your factory
<!-- bite: 717cd81d-a299-41bc-a688-4d04249ef0ea -->

- **Every number here is an assumption to defend.** Uniform gaps, exponential failures and a normal repair time are choices; another factory earns different ones from its own data ([[systems-simulation/29-input-analysis-1|lesson 29]]–[[systems-simulation/32-collecting-and-preparing-data|lesson 32]]).
- **Blocked production borrows a machine.** The case sends idle capacity to another product outside the model, so utilisation here understates the machine's real workload.
- **Averages still hide timing.** Even with correct means (worked example 1), a breakdown meeting a big order is what stock‑outs are made of.

## Check your understanding
<!-- bite: 944ab6d1-1916-4640-9ef6-e93aec1d7f4a -->

Try each one before you open the answer.

1. <!-- q: mcq id="0c4daa71" -->
   A team modelling a bank collects how long each customer waited in line. Why is this the wrong data to feed the model?

   - [ ] Waiting times are always wrong
   - [x] Waiting time is a performance measure the model must predict; the inputs are arrival and service times
   - [ ] Banks don't record waiting times
   - [ ] Waiting times are deterministic

   <details><summary>Answer</summary>

   Waiting time is an output. Feed in the arrival and service times that produce the waits, then use the real waits to validate the model.

   </details>

2. <!-- q: mcq id="c147249f" -->
   In the production control case, which of these inputs are stochastic? Choose all that apply.

   - [x] Time between machine failures
   - [ ] Batch size of 5 units
   - [x] Customer demand size
   - [ ] Warehouse target level of 500

   <details><summary>Answer</summary>

   Time between failures (exponential) and demand size (uniform 50 to 100) are random. Batch size and target level are fixed.

   </details>

3. <!-- q: exact id="4b929bfc" answer="150" -->
   The warehouse fills to 500 units and production blocks. At what stock level does production restart?

   <details><summary>Answer</summary>

   150 units, the reorder point r.

   </details>

4. <!-- q: open id="18a189c4" -->
   The average production rate is higher than the average demand, yet the model still shows stock-outs. Explain how.

   <details><summary>Answer</summary>

   Variability. A random breakdown can stop production for hours just as a large random order arrives, emptying the warehouse even though production keeps up on average. Averages hide this bad timing, which is why the system is simulated.

   </details>

5. <!-- q: open id="9b05fcb3" -->
   Repair time is assumed normal with mean 90 and standard deviation 45 minutes. What problem does this assumption have, and how would you handle it?

   <details><summary>Answer</summary>

   A normal distribution can produce negative values, and a negative repair time makes no sense. 0 is only two standard deviations below the mean, so it would happen about 2% of the time. Truncate the distribution at zero, or use one that is always positive, such as lognormal, and state the choice.

   </details>

## Check your understanding: worked problems
<!-- bite: a5f69aa9-8de0-4ae4-8f6b-019faea5ace2 -->

Formula first, then the values, on each calculable one.

1. <!-- q: exact id="fb001cc0" answer="4" -->
   Customer inter-arrival times in a sister case are uniform between $2$ and $6$ hours. What is their mean, in hours?

   <details><summary>Answer</summary>

   Formula: uniform mean $= (a + b)/2 = (2 + 6)/2 = \mathbf{4}$ hours.

   </details>

2. <!-- q: exact id="eb6b8b40" answer="82" -->
   Production restarts with the warehouse at $90$ units and refills in batches of $5$ to a target of $500$. How many batches is the refill?

   <details><summary>Answer</summary>

   Formula: batches $= (500 - 90)/5 = 410/5 = \mathbf{82}$ batches.

   </details>

3. <!-- q: exact id="4bdb8a8a" answer="70" accept="70%|0.7" -->
   In a run of $10$ customers, $7$ have their demand fully met. What is the service level, as a percentage?

   <details><summary>Answer</summary>

   Formula: service level $= 7/10 \times 100 = \mathbf{70\%}$.

   </details>

4. <!-- q: mcq id="bfc9e8fd" -->
   An analyst merges Monday's peak‑hour samples with Sunday's quiet samples into one arrival dataset "to get more data". What rule from this lesson does that break?

   - [ ] Collect input data, not performance data
   - [x] Combine only homogeneous data from the same conditions
   - [ ] Check for correlation between variables
   - [ ] Watch for unusual circumstances

   <details><summary>Answer</summary>

   Homogeneity: Monday rush and Sunday quiet are different conditions, so merging them fabricates an average day that never occurs and hides both the peak and the lull.

   </details>

## Before moving on
<!-- bite: 03a35aac-0568-48c7-bbd6-76f0ad782e43 -->

You can collect data properly, write a system's assumptions table and trace how its parts interact. **Next:** [[systems-simulation/29-input-analysis-1|29 — Input Analysis 1]].

## Related
<!-- bite: b436a070-c269-449d-8242-6b421d02a5a9 -->

- Previous: [[systems-simulation/27-model-building-1|27 — Model Building 1]] — the eight steps and asking good study questions.
- [[systems-simulation/index|Systems simulation map]]
- [[operations-research/20-inventory-models|Inventory Models]]: the reorder-point idea from the operations research side.

## About this lesson
<!-- bite: d430735c-4907-4c61-9411-925bde034a5c -->

**Level:** Beginner to intermediate. **Covers:** guidelines for collecting data, the production control case, its logic and performance questions, how its parts interact, and the negative repair time assumption.

**Where it sits:** part 2 of 2 on model building.

**Source:** the author's own SSG 517 study notes, sections 5 and 9 (Q1). The flowchart comes from `scripts/diagrams/systems_simulation.py`.

Brought to standard on 2026-12-14: a question opening line, an everyday-picture bite and numbered terms lists; three traced worked examples (the assumptions table read for its means, a stock trace from 500 down to the 150 restart and back in 76 batches, and a four-demand service level of 50%) each pictured from `scripts/diagrams/systems_simulation.py`; pitfalls extended from three to six, a limits bite, a Previous link in Related, and a worked-problems quiz taking the lesson from 5 to 9 questions.
