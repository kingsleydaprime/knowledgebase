---
id: 6a7ab073-2dae-4c0e-a71d-18870e8ab58f
---

# Cloud Migration, Management and Cost

**Moving to the cloud is easy to start and easy to overpay for, so you plan the move, watch what you rent, and switch off what you don't use.**

## Before you start
<!-- bite: d5cb583e-ec08-43af-aa2c-2be7d3200d56 -->

- You know the service models and why data going out costs money: [[devops/08-cloud/01-cloud-fundamentals|Cloud Fundamentals]].
- You know what a replica is, and what RPO and RTO mean: [[devops/08-cloud/04-cloud-databases|Cloud Databases]].

**After this lesson you will be able to:**

1. Choose one of seven ways to move an app, with a reason.
2. Work out how long the data takes to copy, and move a live database with a short stop.
3. Say which tools keep a cloud account in order.
4. Read a bill, and cut it with sums and not with fear.

## What cloud migration is
<!-- bite: 14c18603-1a75-4ddd-92d9-7006b02db312 -->

PayFees has grown. The app, the database and 900 GB of scanned receipts live on one server under a desk in Halima's office, next to the kettle. Last month somebody unplugged it to make tea.

> **Cloud migration is moving programs, data and the work of running them from one place, usually your own machines, to a cloud provider. Moving from one cloud to another is also called migration.**

Did you notice **the work of running them**? People remember to move the program and the data. Then on the first Monday nobody knows who gets the alarm, where the logs are, or who pays the bill.

So this lesson has three parts: move it, manage it, and pay for it.

## Think of it like this
<!-- bite: 1fab420e-5574-4e5a-a027-ff811a02aa08 -->

It is like moving house. First you walk through every room and write down what you have. Some things you throw away. Some go into the van exactly as they are. The old fridge isn't worth the trip, so you buy a new one there. And you don't return the old key before you have slept one night in the new place.

Where it stops matching: you can only sleep in one house. An app can live in both for some weeks, and that is exactly what makes a safe move possible.

## Terms used for migration and cost
<!-- bite: 715d50b4-feef-496f-b5ab-0d0c74c84010 -->

1. **Workload**: This is one app together with everything it needs to run.
2. **Dependency**: This is another program or machine that a workload can't work without.
3. **Cutover**: This is the moment when the users start to use the new place.
4. **Rollback**: This is going back to the old place when the new one fails.
5. **On demand**: This is paying by the hour, with no promise.
6. **Commitment**: This is a promise to pay for one or three years, for a lower price. Providers also call it a reservation or a savings plan.
7. **Right-sizing**: This is renting the size that the work needs, and not the size you were afraid you might need.
8. **Tag**: This is a label on a rented thing, such as `team=payments`.

## Seven ways to move
<!-- bite: ae83994e-5a8f-45aa-b48e-3907ce407b97 -->

| Way | In plain words | At PayFees |
| :-- | :-- | :-- |
| **Retire** | switch it off, because nobody uses it | the old SMS robot |
| **Retain** | leave it where it is, for now | the printer server |
| **Rehost** | the same thing on a rented machine ("lift and shift") | the app, in week one |
| **Relocate** | move whole virtual machines with their platform | nothing; it is for big firms |
| **Replatform** | change one part on the way | their own PostgreSQL becomes a managed one |
| **Repurchase** | stop running it, and pay for a ready service | the mail server becomes hosted mail |
| **Refactor** | rewrite it for the cloud | receipts made by a function, later |

They are called the **seven Rs**. From the top to the bottom the work grows, and mostly so does the gain. Nobody has to choose one for the whole company. You choose for each workload.

![A flow of questions. Is it used? If not, retire. Can it move? If not, retain. Is there a ready service? Then repurchase. Is one part a pain? Then replatform. Must it scale a lot? Then refactor. Otherwise rehost.](../images/cm-rs.svg)

**Trap:** rewriting everything while you move it. When it breaks, was it the new code or the new place? Move first, improve afterwards.

## The plan, step by step
<!-- bite: ce33f319-517f-45aa-9645-f4032a8d58a2 -->

1. **List** every workload, who owns it, how busy it is, and what it depends on. The surprise is always a dependency: a script on somebody's laptop that runs every Friday.
2. **Choose** one of the seven ways for each.
3. **Prepare the ground**: accounts, network, who may do what, logs, and a budget alarm, all before the first app. This is called a **landing zone**.
4. **Pilot** with something small that nobody will cry about.
5. **Copy the data**, and keep the copy up to date.
6. **Cut over**, at a quiet hour, with a rollback that you have tried.
7. **Watch** for some weeks, and only then switch off the old server.

Step 7 has a second half: **do** switch it off. Many companies pay for both houses for a year.

## How long will the copy take?
<!-- bite: 3654e648-1fac-4d07-b3d7-6eb63b1aa707 -->

$$t = \dfrac{D}{B \times u}$$

- $t$ is the time, in seconds (s).
- $D$ is the data in megabits (Mb). One byte is 8 bits, so 1 GB is 8,000 Mb.
- $B$ is the speed of the line, in megabits a second (Mb/s).
- $u$ is the part of the line that you may really use.

That 8 catches everybody once. Files are sold in **bytes** and lines are sold in **bits**.

## Worked example 1: 900 GB of receipts
<!-- bite: eb7bd78c-327f-47f2-addc-a3ae3771250b -->

The office line is 100 Mb/s, and the move may use 80% of it.

**What we know:** $D = 900$ GB, $B = 100$ Mb/s, $u = 0.8$. **What we want:** $t = ?$

$$\begin{aligned}
D &= \text{gigabytes} \times 8000 &&\text{put the value in} \\
D &= 900 \times 8000 &&\text{multiply} \\
D &= 7200000 \text{ Mb}
\end{aligned}$$

$$\begin{aligned}
t &= \dfrac{D}{B \times u} &&\text{put the values in} \\
t &= \dfrac{7200000}{100 \times 0.8} &&\text{multiply below} \\
t &= \dfrac{7200000}{80} &&\text{divide} \\
t &= 90000 \text{ s} &&\text{divide by 3600 to get hours} \\
t &= \mathbf{25 \text{ h}}
\end{aligned}$$

A day and a night. That is fine, because the app keeps working during the copy. For hundreds of terabytes the sum gives months, and then the providers will post you a box of disks. A van full of disks is still one of the fastest networks in the world.

## Moving a live database
<!-- bite: 076103e6-7627-471c-b1f6-450bf9f3b20c -->

You can't stop the app for 25 hours. So don't. Use a replica:

1. Copy the database to the new place while the old one works.
2. Let the new copy follow the old one, change by change, until it is only a second behind.
3. At a quiet hour, stop new writes. Wait until the new copy has everything. Count the rows on both sides.
4. Point the app at the new place, and allow writes again.
5. Keep the old one, untouched, for the rollback.

![Four stages. First a bulk copy while the old database serves. Then the new one follows it. Then a short stop, with no writes. Then the new one serves and the old one waits as a rollback.](../images/cm-cutover.svg)

The parents see a few minutes of "please try again soon". One more thing: the internet remembers old addresses for a time called the **TTL**, set in the DNS record. Lower it to a minute, a day **before** the move. Otherwise some phones will knock on the old door until tomorrow.

And a rollback has an end. After the first new payment is saved in the new place, going back means losing it, or copying it back. Decide before the night at which point you no longer turn round.

## Tools that keep the account in order
<!-- bite: 1ba5424e-7fdf-4f5e-86f1-b6706db4f480 -->

| Question | Tool | Examples |
| :-- | :-- | :-- |
| How do I make things? | a web console for looking, and code for making | Terraform |
| Who may do what? | identity and access (IAM) | roles with only the rights needed |
| Is it healthy? | metrics, logs and alarms | CloudWatch, Azure Monitor, Cloud Monitoring |
| Who changed it? | an audit log | CloudTrail, Azure Activity Log, Cloud Audit Logs |
| Is anything against the rules? | policies that check by themselves | "no public storage", "every thing has a tag" |
| Who is spending? | tags, budgets and cost reports | Cost Explorer, Microsoft Cost Management |

If you do only three on the first day, do these: put a second factor on the main account and stop using it, switch on the audit log, and set a budget alarm. An account without a budget alarm is like a tap that you can't see.

## Where the money goes
<!-- bite: 8eab895b-3b49-43bd-8a2d-d426d0b56c55 -->

Every cloud bill is made of three kinds of line:

$$\text{cost} = \text{hours} \times \text{price} + \text{GB kept} \times \text{price} + \text{GB going out} \times \text{price}$$

- **Hours**: machines, whether they work or sleep.
- **GB kept**: disks, files, and old snapshots that everybody has forgotten.
- **GB going out**: called **egress**. Coming in is usually free. Guess why.

![A bill as one bar: machines 140 dollars, database 120, storage and egress 45, people's time 100, together 405, next to the old server at 515.](../images/cm-bill.svg)

## Worked example 2: is the cloud cheaper for PayFees?
<!-- bite: ab8eccb0-f91b-4483-a83c-ddb0dc8803cb -->

(All the prices in this lesson are made up, but of the right size.)

The server under the desk cost \$6,000 and lasts four years. Power, cooling and the line are \$90 a month. Looking after it takes \$300 a month of somebody's time.

**What we know:** \$6,000 over 48 months, \$90, \$300. **What we want:** cost a month $= ?$

$$\begin{aligned}
\text{own} &= \dfrac{\text{price}}{\text{months}} + \text{power} + \text{time} &&\text{put the values in} \\
\text{own} &= \dfrac{6000}{48} + 90 + 300 &&\text{divide} \\
\text{own} &= 125 + 90 + 300 &&\text{add the first two} \\
\text{own} &= 215 + 300 &&\text{add} \\
\text{own} &= \mathbf{\$515}
\end{aligned}$$

In the cloud: two machines at \$70, a managed database at \$120, storage and egress at \$45, and \$100 of somebody's time.

$$\begin{aligned}
\text{cloud} &= \text{machines} + \text{database} + \text{storage} + \text{time} &&\text{put the values in} \\
\text{cloud} &= 2 \times 70 + 120 + 45 + 100 &&\text{multiply} \\
\text{cloud} &= 140 + 120 + 45 + 100 &&\text{add the first two} \\
\text{cloud} &= 260 + 45 + 100 &&\text{add the next one} \\
\text{cloud} &= 305 + 100 &&\text{add} \\
\text{cloud} &= \mathbf{\$405}
\end{aligned}$$

Now cover the "time" with your hand. The server costs \$215 and the cloud \$305, and the cloud looks like a bad idea. Whoever forgets people's time gets the wrong answer. The full sum, with everything in it, is called the **total cost of ownership (TCO)**.

## Right-sizing
<!-- bite: 4492fca2-b942-421e-8a1c-1a39a83fc520 -->

When people move, they copy the old size, "to be safe". The old size was bought for the busiest day of a year that never came. So look at how busy the machine really is:

$$\text{size needed} = \text{size now} \times \dfrac{\text{busiest use}}{\text{use you accept}}$$

## Worked example 3: a machine that yawns
<!-- bite: 203e7b41-1c11-406b-b73c-50e55a4ec0e5 -->

PayFees rents 8 virtual processors for \$280 a month. In a normal month the busiest hour uses 14% of them. We accept 60%.

**What we know:** 8 processors, 0.14, 0.60. **What we want:** size needed $= ?$

$$\begin{aligned}
\text{size} &= \text{size now} \times \dfrac{\text{busiest use}}{\text{use accepted}} &&\text{put the values in} \\
\text{size} &= 8 \times \dfrac{0.14}{0.60} &&\text{multiply on top} \\
\text{size} &= \dfrac{1.12}{0.60} &&\text{divide} \\
\text{size} &= 1.87 &&\text{round up} \\
\text{size} &= \mathbf{2}
\end{aligned}$$

Two processors, for \$70. And the first week of term? For that you let more machines start by themselves, and stop again after it (**autoscaling**). You don't feed a horse the whole year for one race.

Check the memory with the same sum. The bigger answer wins.

## Promise, or pay by the hour?
<!-- bite: 99d2e22a-275f-47cc-87bb-89c91c497df0 -->

If you promise to pay for a year, the price falls. But you then pay for **every** hour, used or not. So the promise is only cheaper when the machine runs more than this part of the time:

$$u_{\text{equal}} = \dfrac{\text{committed price}}{\text{on-demand price}}$$

There is a third price. **Spot** machines are spare ones at a big discount, and the provider may take them back with a minute or two of warning. They are good for work that can stop and start, such as making 10,000 receipts at night. Don't put the database there.

## Worked example 4: the test machine
<!-- bite: dd4ae896-a931-4dd2-907a-d7d12b8ba28c -->

On demand it costs \$0.10 an hour, and with a promise \$0.06. A month has 730 hours. The testers use it for 220 hours.

**What we know:** 0.10, 0.06, 730 h, 220 h. **What we want:** $u_{\text{equal}} = ?$, and the cheaper way $= ?$

$$\begin{aligned}
u_{\text{equal}} &= \dfrac{\text{committed}}{\text{on demand}} &&\text{put the values in} \\
u_{\text{equal}} &= \dfrac{0.06}{0.10} &&\text{divide} \\
u_{\text{equal}} &= \mathbf{0.6}
\end{aligned}$$

$$\begin{aligned}
\text{hours} &= u_{\text{equal}} \times 730 &&\text{put the value in} \\
\text{hours} &= 0.6 \times 730 &&\text{multiply} \\
\text{hours} &= \mathbf{438 \text{ h}}
\end{aligned}$$

220 is far below 438, so don't promise. On demand it costs \$22, and with the promise \$43.80.

But this only works if somebody switches it **off** at 6 p.m. Let a timer do that. People forget; timers don't have plans for the evening.

![Cost against hours used. The promise is a level line at 43.80 dollars. On demand rises from zero and crosses it at 438 hours. The test machine is at 220 hours, on the cheaper side.](../images/cm-commit.svg)

**Your turn.** The app's main machine runs all 730 hours. How much does the promise save in a month?

<details><summary>Check</summary>

**What we know:** 730 h, 0.10 and 0.06 dollars an hour. **What we want:** saving $= ?$

$$\begin{aligned}
\text{saving} &= \text{hours} \times (\text{on demand} - \text{committed}) &&\text{put the values in} \\
\text{saving} &= 730 \times (0.10 - 0.06) &&\text{subtract} \\
\text{saving} &= 730 \times 0.04 &&\text{multiply} \\
\text{saving} &= \mathbf{\$29.20}
\end{aligned}$$

</details>

## Worked example 5: will we pass the budget?
<!-- bite: 2484ffe2-5c28-4243-b458-14023ebcaac8 -->

Don't wait for the bill. After some days, stretch what you have spent over the whole month:

$$\text{forecast} = \dfrac{\text{spent so far}}{\text{days so far}} \times \text{days in the month}$$

The budget is \$400. On day 12 of a 30-day month, PayFees has spent \$186.

**What we know:** \$186, 12 days, 30 days. **What we want:** forecast $= ?$

$$\begin{aligned}
\text{forecast} &= \dfrac{\text{spent}}{\text{days}} \times 30 &&\text{put the values in} \\
\text{forecast} &= \dfrac{186}{12} \times 30 &&\text{divide} \\
\text{forecast} &= 15.5 \times 30 &&\text{multiply} \\
\text{forecast} &= \mathbf{\$465}
\end{aligned}$$

It is \$65 too much, and 18 days are left to do something about it. That is why the alarm looks at the **forecast** and not at the bill.

But is \$465 bad? If the number of schools doubled, it may be wonderful. So good teams also follow the **unit cost**: \$405 for 8,100 payments is \$0.05 a payment. When the bill rises and the unit cost falls, you are growing. When both rise, something is leaking.

Treating cost as part of the engineering, by engineers and accountants together, is called **FinOps**.

## Cost on one page
<!-- bite: 8d71e9a7-9d26-480d-8e47-7bd1311e77f3 -->

Do these in this order. The first ones are free and nobody notices them.

1. **Delete** what nobody uses: loose disks, old snapshots, forgotten test machines.
2. **Switch off** what sleeps: tests at night and at weekends.
3. **Right-size** what yawns.
4. **Move old files** to cheaper storage by a rule. A receipt from 2021 can sleep in the cold.
5. **Stop egress**: a cache or CDN near the users, and services that talk to each other in one region.
6. **Promise** for what is left and always runs. Do this last. If you promise first, you have promised to pay for the waste.

## Common pitfalls
<!-- bite: d2d37d99-7bc2-472c-8c83-70c0b5a007c6 -->

1. **Bits and bytes.** Without the 8, the copy seems to take 3 hours and takes 25.
2. **Forgetting people's time** in the comparison.
3. **Moving without a list of dependencies.**
4. **A rollback that nobody has tried.**
5. **Never switching off the old place.**
6. **Promising before cleaning up.**
7. **A machine without a tag.** Nobody knows whose it is, so nobody dares to delete it.

## Check your understanding
<!-- bite: f2f05e24-41c0-4b33-8ef8-5cf36502329b -->

1. <!-- q: mcq id="e58881f1" -->
   A school replaces its own mail server with a paid mail service. Which way of moving is that?

   - [ ] Rehost
   - [x] Repurchase
   - [ ] Refactor

   <details><summary>Answer</summary>

   Repurchase: stop running your own, and pay for a ready service.

   </details>

2. <!-- q: mcq id="4d4a21d3" -->
   What should you do a day before the cutover?

   - [ ] Delete the old database
   - [x] Lower the TTL of the DNS record
   - [ ] Buy a three-year commitment

   <details><summary>Answer</summary>

   Lower the TTL, so that phones and browsers forget the old address quickly.

   </details>

3. <!-- q: gap id="cfa85be2" answers="egress" -->
   Moving data into a cloud is usually free. Data that goes out is called ___, and it costs money.

   <details><summary>Answer</summary>

   Egress.

   </details>

4. <!-- q: mcq id="1ad20287" -->
   Which work suits a spot machine?

   - [ ] The main database
   - [ ] The login page
   - [x] Making 10,000 receipts at night

   <details><summary>Answer</summary>

   The receipts. If the machine is taken away, the job goes on later with another one.

   </details>

5. <!-- q: open id="a569bf67" -->
   Why should you buy a commitment last, after deleting, switching off and right-sizing?

   <details><summary>Answer</summary>

   A commitment is a promise to pay for a certain amount of use for one or three years. If you promise first, you also promise to pay for the machines that are too big or not needed. Clean up first, look at what always runs, and promise only that much.

   </details>

## Check your understanding: worked problems
<!-- bite: 33f4eef8-cece-4231-8a00-ddf2295c4d0b -->

1. <!-- q: exact id="376abfd5" answer="5" -->
   A clinic must copy 180 GB over a 100 Mb/s line, of which it may use 80%. How many hours does it take?

   <details><summary>Answer</summary>

   **What we know:** 180 GB, 100 Mb/s, 0.8. **What we want:** $t = ?$

   $$\begin{aligned}
   D &= \text{gigabytes} \times 8000 &&\text{put the value in} \\
   D &= 180 \times 8000 &&\text{multiply} \\
   D &= 1440000 \text{ Mb}
   \end{aligned}$$

   $$\begin{aligned}
   t &= \dfrac{D}{B \times u} &&\text{put the values in} \\
   t &= \dfrac{1440000}{100 \times 0.8} &&\text{multiply below} \\
   t &= \dfrac{1440000}{80} &&\text{divide} \\
   t &= 18000 \text{ s} &&\text{divide by 3600} \\
   t &= \mathbf{5 \text{ h}}
   \end{aligned}$$

   </details>

2. <!-- q: exact id="b222b037" answer="4" -->
   A machine has 16 processors, and its busiest hour uses 15% of them. You accept 60%. How many processors do you need?

   <details><summary>Answer</summary>

   **What we know:** 16, 0.15, 0.60. **What we want:** size $= ?$

   $$\begin{aligned}
   \text{size} &= \text{size now} \times \dfrac{\text{busiest use}}{\text{use accepted}} &&\text{put the values in} \\
   \text{size} &= 16 \times \dfrac{0.15}{0.60} &&\text{divide} \\
   \text{size} &= 16 \times 0.25 &&\text{multiply} \\
   \text{size} &= \mathbf{4}
   \end{aligned}$$

   </details>

3. <!-- q: exact id="7935f951" answer="511" -->
   On demand a machine costs \$0.20 an hour, and with a promise \$0.14. A month has 730 hours. From how many hours a month is the promise cheaper?

   <details><summary>Answer</summary>

   **What we know:** 0.20, 0.14, 730 h. **What we want:** hours $= ?$

   $$\begin{aligned}
   u_{\text{equal}} &= \dfrac{\text{committed}}{\text{on demand}} &&\text{put the values in} \\
   u_{\text{equal}} &= \dfrac{0.14}{0.20} &&\text{divide} \\
   u_{\text{equal}} &= 0.7
   \end{aligned}$$

   $$\begin{aligned}
   \text{hours} &= u_{\text{equal}} \times 730 &&\text{put the value in} \\
   \text{hours} &= 0.7 \times 730 &&\text{multiply} \\
   \text{hours} &= \mathbf{511 \text{ h}}
   \end{aligned}$$

   </details>

4. <!-- q: exact id="0a9f3e9f" answer="270" -->
   A shop has spent \$72 in the first 8 days of a 30-day month. What is its forecast for the month, in dollars?

   <details><summary>Answer</summary>

   **What we know:** \$72, 8 days, 30 days. **What we want:** forecast $= ?$

   $$\begin{aligned}
   \text{forecast} &= \dfrac{\text{spent}}{\text{days}} \times 30 &&\text{put the values in} \\
   \text{forecast} &= \dfrac{72}{8} \times 30 &&\text{divide} \\
   \text{forecast} &= 9 \times 30 &&\text{multiply} \\
   \text{forecast} &= \mathbf{\$270}
   \end{aligned}$$

   </details>

## Flashcards
<!-- bite: 974667ea-1ea4-4e67-b8e0-03137bcbeed8 -->

1. <!-- card: id="7d597387" --> Name the seven Rs of migration.

   <details><summary>Answer</summary>

   Retire, retain, rehost, relocate, replatform, repurchase, refactor.

   </details>

2. <!-- card: id="ed83dbab" --> How do you move a live database with a short stop?

   <details><summary>Answer</summary>

   Copy it while the old one works, let the copy follow the changes, stop writes for a few minutes, check, and point the app at the new one.

   </details>

3. <!-- card: id="048a9466" --> When is a commitment cheaper than on demand?

   <details><summary>Answer</summary>

   When the machine runs for more than (committed price ÷ on-demand price) of the time.

   </details>

4. <!-- card: id="c02fa3a5" --> What is unit cost, and why follow it?

   <details><summary>Answer</summary>

   The bill divided by the work done, such as dollars per payment. It tells growth from waste.

   </details>

5. <!-- card: id="b07488ef" --> What is a landing zone?

   <details><summary>Answer</summary>

   The account, network, access rules, logs and budgets that are ready before the first app moves in.

   </details>

## Practice — independent task
<!-- bite: df46c0e7-38be-4571-a603-a0db7d742804 -->

Plan a move for an office that you know: a school, a church, a shop, or your department.

1. List five things that it runs or keeps, and choose one of the seven Rs for each, with a reason.
2. Guess the size of the files and the speed of the line, and work out the hours of copying.
3. Work out the monthly cost of what they have now, with people's time in it. Then open one provider's price calculator (no account is needed), and price the new place.
4. Write the rollback in three sentences. Say until when it is possible.

**Done when:** you have one page with the five choices, the hours, the two monthly costs side by side, and the rollback.

## Before moving on
<!-- bite: 16743290-6cae-4ea7-a3ea-fcf9cffc2a75 -->

You are done when you can, with the lesson closed:

- [ ] Name the seven ways, and choose one for an app.
- [ ] Work out the time of a copy, with the 8 in it.
- [ ] Describe a cutover with a rollback.
- [ ] Right-size a machine, and find the hours at which a promise pays.
- [ ] Say in which order to cut a bill.

PayFees now runs in a tidy cloud. Its nearest region is an ocean away, though, and a parent in Lagos waits for every tap. Must the computer be so far from the person? **Next:** [[devops/08-cloud/06-edge-computing-and-multi-cloud|Edge Computing and Multi-Cloud]].

## Related
<!-- bite: 7a272c32-fd86-4488-b72f-c75f5fc3da1f -->

- [[devops/09-infrastructure-as-code/01-provisioning-and-terraform|Provisioning and Terraform]]: making the new place from code
- [[devops/08-cloud/aws-cloud-reference|AWS Reference]]: IAM, monitoring and cost tools at one provider
- [[devops/08-cloud/03-object-storage-and-direct-uploads|Object Storage and Direct Uploads]]: where the receipts will live

## About this lesson
<!-- bite: fcd0fd33-0394-4094-aa8c-1dabedc26e34 -->

**Level:** Beginner to intermediate. **Covers:** the seven Rs, a migration plan, copy time, live database cutover, management tools, total cost, right-sizing, commitments and spot, forecasts and unit cost. Part of the LAG-SSG 559 (Cloud Computing) outline in the [[unilag-ccmas-systems-engineering/index|UNILAG CCMAS Systems Engineering]] course guide. All prices are made up for teaching; use a provider's calculator before you decide. Every worked number is checked, and every picture drawn, by `scripts/diagrams/cloud_migration.py`.
