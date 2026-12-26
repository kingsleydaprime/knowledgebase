---
id: 2f54e059-d205-4921-92b2-73463d3c72c9
kind: exam
minutes: 120
choose: 4
---

# LAG-SSG 559 Mock Exam 3

This paper covers serverless costs, design patterns, safe releases, recovery after an accident, total cost, and edge computing. Sit it closed book, on paper, in one go. You need a calculator.

**Instructions:** answer **any four questions out of six**. Each question carries 15 marks, so the paper is out of 60 marks. Time allowed: **2 hours**, about 30 minutes a question. Start every calculation with the formula, and show all your working, because most of the marks are for the steps. The app counts your best four questions. The worked answers open after you hand in; mark yourself honestly against them.

Take one year as 8,760 hours and one month as 730 hours. Light travels 200 km in one millisecond in a glass fibre. 1 GB is 8,000 Mb.

## Question 1

### (a) A machine or a function?
<!-- q: open id="f4dc66d3" marks="6" -->

A virtual machine costs \$36 a month. A function costs \$0.000012 for each run. (i) At how many runs a month do they cost the same? (ii) A clinic's reminder service has 40,000 runs a day for 30 days. What does the function cost it, and which one do you choose? (6 marks)

<details><summary>Solution</summary>

**What we know:** \$36 a month, \$0.000012 a run, 40,000 runs a day, 30 days. **What we want:** runs $= ?$, cost $= ?$

$$\begin{aligned}
\text{runs} &= \dfrac{\text{price of the machine}}{\text{price of one run}} &&\text{put the values in} \\
\text{runs} &= \dfrac{36}{0.000012} &&\text{divide} \\
\text{runs} &= \mathbf{3000000}
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
\text{runs} &= \text{runs a day} \times \text{days} &&\text{put the values in} \\
\text{runs} &= 40000 \times 30 &&\text{multiply} \\
\text{runs} &= \mathbf{1200000}
\end{aligned}$$

This earns (1 mark).

$$\begin{aligned}
\text{cost} &= \text{runs} \times \text{price of one run} &&\text{put the values in} \\
\text{cost} &= 1200000 \times 0.000012 &&\text{multiply} \\
\text{cost} &= \mathbf{\$14.40}
\end{aligned}$$

This earns (2 marks).

Choose the function, because 1.2 million is below 3 million (1 mark).

**Revise:** [[devops/08-cloud/02-serverless|Serverless]].

</details>

### (b) The first call of the morning
<!-- q: open id="81c8c007" marks="5" -->

A warm function answers in 60 ms. A cold start adds 900 ms, and 4% of the calls are cold. Find the average time. Then say why the clinic still gets angry calls although the average looks fine, and give one way to have fewer cold starts. (5 marks)

<details><summary>Solution</summary>

**What we know:** warm 60 ms, extra 900 ms, part cold 0.04. **What we want:** average $= ?$

$$\begin{aligned}
t_{\text{avg}} &= \text{warm} + \text{part cold} \times \text{extra} &&\text{put the values in} \\
t_{\text{avg}} &= 60 + 0.04 \times 900 &&\text{multiply} \\
t_{\text{avg}} &= 60 + 36 &&\text{add} \\
t_{\text{avg}} &= \mathbf{96 \text{ ms}}
\end{aligned}$$

This earns (3 marks).

Nobody lives in the average. 4 people of every 100 wait 960 ms, and they are the ones who call (1 mark). Keep some copies warm for a price, or make the package smaller, or use a lighter language. One is enough (1 mark).

**Revise:** [[devops/08-cloud/02-serverless|Serverless]].

</details>

### (c) Does it fit?
<!-- q: open id="9f38ef17" marks="4" -->

For each job, say if a function fits, with a reason: (i) making a small picture each time somebody uploads a photo, (ii) a game server that must keep 40 players connected for hours, (iii) a report every Friday at 6 a.m., (iv) a service that is busy at the same high level day and night. (4 marks)

<details><summary>Solution</summary>

1. Yes. One event, one short job (1 mark).
2. No. It is long, and it must remember its players (1 mark).
3. Yes. It costs nothing for the rest of the week (1 mark).
4. No. At steady high load a machine is cheaper (1 mark).

**Revise:** [[devops/08-cloud/02-serverless|Serverless]].

</details>

## Question 2

### (a) Try again, but politely
<!-- q: open id="d61c613a" marks="6" -->

An app calls a bank, and the call fails. The app makes 5 tries in all. Before the second try it waits 0.5 s, and each later wait is twice the one before. (i) List the waits, and find how long it waits altogether. (ii) What is jitter for? (iii) Which property must "take the money" have before you dare to retry it? (6 marks)

<details><summary>Solution</summary>

**What we know:** first wait 0.5 s, doubled each time, 5 tries and so 4 waits. **What we want:** total $= ?$

The waits are 0.5 s, 1 s, 2 s and 4 s (2 marks).

$$\begin{aligned}
\text{total} &= w_1 + w_2 + w_3 + w_4 &&\text{put the values in} \\
\text{total} &= 0.5 + 1 + 2 + 4 &&\text{add the first two} \\
\text{total} &= 1.5 + 2 + 4 &&\text{add the next one} \\
\text{total} &= 3.5 + 4 &&\text{add} \\
\text{total} &= \mathbf{7.5 \text{ s}}
\end{aligned}$$

This earns (2 marks).

Jitter makes each wait a little random, so that a thousand phones don't all knock again in the same moment (1 mark). The call must be **idempotent**: doing it twice has the same result as doing it once, or the customer pays twice (1 mark).

**Revise:** [[devops/11-delivery-and-advanced/04-cloud-design-patterns|Cloud Design Patterns]].

</details>

### (b) A queue at lunch time
<!-- q: open id="98727b4b" marks="5" -->

At lunch a food app gets 300 orders a minute for 10 minutes. The kitchen program can handle 120 a minute. After lunch only 20 a minute come in. A queue stands in between. How long is the queue at the end of lunch, and how long does it take to empty? (5 marks)

<details><summary>Solution</summary>

**What we know:** in 300 a minute, out 120 a minute, 10 minutes; later in 20 a minute. **What we want:** queue $= ?$, time $= ?$

$$\begin{aligned}
\text{queue} &= (\text{in} - \text{out}) \times \text{time} &&\text{put the values in} \\
\text{queue} &= (300 - 120) \times 10 &&\text{subtract} \\
\text{queue} &= 180 \times 10 &&\text{multiply} \\
\text{queue} &= \mathbf{1800}
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
\text{time} &= \dfrac{\text{queue}}{\text{out} - \text{in}} &&\text{put the later values in} \\
\text{time} &= \dfrac{1800}{120 - 20} &&\text{subtract} \\
\text{time} &= \dfrac{1800}{100} &&\text{divide} \\
\text{time} &= \mathbf{18 \text{ minutes}}
\end{aligned}$$

This earns (3 marks).

**Revise:** [[devops/11-delivery-and-advanced/04-cloud-design-patterns|Cloud Design Patterns]].

</details>

### (c) The circuit breaker
<!-- q: sketch id="b9c3b64b" marks="4" -->

Draw the three states of a circuit breaker, with arrows that say what makes it move from one to the next. (4 marks)

<details><summary>Solution</summary>

![Three states. Closed goes to open after many failures. Open goes to half-open after a wait. Half-open goes back to closed when the test call works, and back to open when it fails.](../../devops/images/c559-m3-breaker.svg)

**What to check in your drawing:**

- Closed: calls pass. Many failures open it (1 mark).
- Open: calls fail at once, without trying (1 mark).
- After a wait it goes to half-open, and lets one test call through (1 mark).
- The test works: closed. The test fails: open again (1 mark).

**Revise:** [[devops/11-delivery-and-advanced/04-cloud-design-patterns|Cloud Design Patterns]].

</details>

## Question 3

### (a) A small bird first
<!-- q: open id="31e2ca0a" marks="6" -->

A shop has 20,000 users an hour. A new version has a fault that hits 8% of the people who use it. The team first sends only 5% of the users to it, and stops after one hour. How many people meet the fault? How many would meet it in that hour if everybody had got the new version? What is this way of releasing called? (6 marks)

<details><summary>Solution</summary>

**What we know:** 20,000 users, 5% on the new version, 8% meet the fault. **What we want:** people hit $= ?$ in both cases

$$\begin{aligned}
\text{hit} &= \text{users} \times \text{share} \times \text{fault} &&\text{put the values in} \\
\text{hit} &= 20000 \times 0.05 \times 0.08 &&\text{multiply the first two} \\
\text{hit} &= 1000 \times 0.08 &&\text{multiply} \\
\text{hit} &= \mathbf{80}
\end{aligned}$$

This earns (3 marks).

$$\begin{aligned}
\text{hit} &= \text{users} \times \text{fault} &&\text{put the values in} \\
\text{hit} &= 20000 \times 0.08 &&\text{multiply} \\
\text{hit} &= \mathbf{1600}
\end{aligned}$$

This earns (2 marks).

It is a **canary** release (1 mark).

**Revise:** [[devops/05-ci-cd/11-deployment-strategies-2/index|Deployment Strategies 2]].

</details>

### (b) From a push to the people
<!-- q: open id="c38735d0" marks="5" -->

Put these steps of a pipeline in order, and say in a few words what each is for: deploy to production; run the tests; build the image; deploy to staging; fetch the code. Why should the same image go to staging and to production? (5 marks)

<details><summary>Solution</summary>

Fetch the code, run the tests, build the image, deploy to staging, deploy to production. (Building before testing is also right, if the tests run in the image.) This order earns (2 marks).

The tests find mistakes early and cheaply, the image packs the app once, staging is a rehearsal, and production is for the people (2 marks).

If you build again for production, you ship something that nobody has tested (1 mark).

**Revise:** [[devops/05-ci-cd/01-ci-cd-concepts|CI/CD Concepts]].

</details>

### (c) Somebody clicked
<!-- q: open id="383719c4" marks="4" -->

A team makes everything with Terraform. One night a colleague opens a port in the web console "just for now". What does the next `terraform plan` show? What is this difference called? What should the team do about the port? (4 marks)

<details><summary>Solution</summary>

The plan shows that the real firewall is no longer like the file, and offers to close the port again (1 mark). It is called **drift** (1 mark).

If the port isn't needed, apply, and it is closed (1 mark). If it is needed, write it in the file, have it reviewed, and apply that (1 mark).

**Revise:** [[devops/09-infrastructure-as-code/01-provisioning-and-terraform|Provisioning and Terraform]].

</details>

## Question 4

### (a) Ten o'clock and two minutes
<!-- q: open id="0ab1cb1e" marks="5" -->

A bus company's database dies at 10:02. The last saved log is from 09:55. The database works again at 10:47. The company takes 600 payments an hour. (i) How many minutes of data are lost? (ii) How long was it down? (iii) How many payments are lost? (iv) The company had promised itself an RPO of 5 minutes and an RTO of 1 hour. Which promise did it keep? (5 marks)

<details><summary>Solution</summary>

**What we know:** last log 09:55, accident 10:02, back at 10:47, 600 payments an hour. **What we want:** gap $= ?$, down $= ?$, lost $= ?$

The gap is 7 minutes (1 mark), and it was down for 45 minutes (1 mark).

$$\begin{aligned}
\text{lost} &= \text{rate} \times \text{gap} &&\text{put the values in} \\
\text{lost} &= 600 \times \dfrac{7}{60} &&\text{multiply on top} \\
\text{lost} &= \dfrac{4200}{60} &&\text{divide} \\
\text{lost} &= \mathbf{70}
\end{aligned}$$

This earns (2 marks).

45 minutes is within the RTO of an hour. 7 minutes is more than the RPO of 5, so that promise was broken (1 mark).

**Revise:** [[devops/08-cloud/04-cloud-databases|Cloud Databases]].

</details>

### (b) "We have three replicas, so we need no backup"
<!-- q: open id="da40b523" marks="5" -->

Is that true? Tell a story of an accident that three replicas don't survive. Name two kinds of backup that a managed database offers, and one thing that must be done with backups regularly. (5 marks)

<details><summary>Solution</summary>

It isn't true (1 mark). For example: a program with a mistake sets every ticket price to zero, and all three replicas copy it within a second (1 mark).

Snapshots, a full copy at one moment (1 mark), and point-in-time recovery, which replays the log up to the minute that you choose (1 mark). Restore one regularly, and time it (1 mark).

**Revise:** [[devops/08-cloud/04-cloud-databases|Cloud Databases]].

</details>

### (c) What is still yours?
<!-- q: open id="130d3ba8" marks="5" -->

The bus company moves to a managed database and wants to dismiss its database person. Name two jobs that the provider now does, and three that somebody in the company must still do. (5 marks)

<details><summary>Solution</summary>

Provider, any two (2 marks): replacing broken hardware; installing and patching the database; making backups; switching over to the standby.

Company, any three (3 marks): designing the tables; adding indexes and mending slow queries; deciding who may read what; choosing the size of the machine; choosing the RPO and the RTO; practising the restore.

**Revise:** [[devops/08-cloud/04-cloud-databases|Cloud Databases]].

</details>

## Question 5

### (a) Under the desk or in the cloud?
<!-- q: open id="e40565f9" marks="6" -->

A server costs \$7,200 and lasts 60 months. Power and the line cost \$60 a month, and looking after it takes \$250 a month of somebody's time. The same work in the cloud needs machines for \$90, a database for \$110, storage and egress for \$30, and \$80 of somebody's time. Find both costs a month, and the difference. (6 marks)

<details><summary>Solution</summary>

**What we know:** \$7,200 over 60 months, \$60, \$250; in the cloud \$90, \$110, \$30, \$80. **What we want:** own $= ?$, cloud $= ?$, difference $= ?$

$$\begin{aligned}
\text{own} &= \dfrac{\text{price}}{\text{months}} + \text{power} + \text{time} &&\text{put the values in} \\
\text{own} &= \dfrac{7200}{60} + 60 + 250 &&\text{divide} \\
\text{own} &= 120 + 60 + 250 &&\text{add the first two} \\
\text{own} &= 180 + 250 &&\text{add} \\
\text{own} &= \mathbf{\$430}
\end{aligned}$$

This earns (3 marks).

$$\begin{aligned}
\text{cloud} &= \text{machines} + \text{database} + \text{storage} + \text{time} &&\text{put the values in} \\
\text{cloud} &= 90 + 110 + 30 + 80 &&\text{add the first two} \\
\text{cloud} &= 200 + 30 + 80 &&\text{add the next one} \\
\text{cloud} &= 230 + 80 &&\text{add} \\
\text{cloud} &= \mathbf{\$310}
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
\text{difference} &= \text{own} - \text{cloud} &&\text{put the values in} \\
\text{difference} &= 430 - 310 &&\text{subtract} \\
\text{difference} &= \mathbf{\$120 \text{ a month}}
\end{aligned}$$

This earns (1 mark).

**Revise:** [[devops/08-cloud/05-cloud-migration-management-and-cost|Cloud Migration, Management and Cost]].

</details>

### (b) Day nine
<!-- q: open id="d4c40762" marks="5" -->

The cloud budget is \$420 for a 30-day month. After 9 days the bill is \$135. Find the forecast, and say by how much it misses the budget. At the end the bill is \$450 for 9,000 tickets sold. Find the cost of one ticket. (5 marks)

<details><summary>Solution</summary>

**What we know:** \$135, 9 days, 30 days, budget \$420; \$450 for 9,000 tickets. **What we want:** forecast $= ?$, unit cost $= ?$

$$\begin{aligned}
\text{forecast} &= \dfrac{\text{spent}}{\text{days}} \times 30 &&\text{put the values in} \\
\text{forecast} &= \dfrac{135}{9} \times 30 &&\text{divide} \\
\text{forecast} &= 15 \times 30 &&\text{multiply} \\
\text{forecast} &= \mathbf{\$450}
\end{aligned}$$

This earns (2 marks).

That is \$30 too much (1 mark).

$$\begin{aligned}
\text{unit cost} &= \dfrac{\text{bill}}{\text{tickets}} &&\text{put the values in} \\
\text{unit cost} &= \dfrac{450}{9000} &&\text{divide} \\
\text{unit cost} &= \mathbf{\$0.05}
\end{aligned}$$

This earns (2 marks).

**Revise:** [[devops/08-cloud/05-cloud-migration-management-and-cost|Cloud Migration, Management and Cost]].

</details>

### (c) Whose machine is this?
<!-- q: open id="c9efee4f" marks="4" -->

Somebody finds a machine that has run for eight months, and nobody knows what it does. Explain how tags, an audit log and a budget alarm would each have helped, and say what you do with the machine now. (4 marks)

<details><summary>Solution</summary>

- A **tag** would name the team that owns it (1 mark).
- The **audit log** shows who made it, and when (1 mark).
- The **budget alarm** would have shown the extra cost in the first month (1 mark).

Ask around, make a snapshot, and **stop** it for a week or two. If nobody complains, delete it (1 mark).

**Revise:** [[devops/08-cloud/05-cloud-migration-management-and-cost|Cloud Migration, Management and Cost]].

</details>

## Question 6

### (a) A tomato on a belt
<!-- q: open id="159a09da" marks="6" -->

A camera over a belt takes a picture of 5 Mb of each tomato. The line to the cloud is 25 Mb/s, the round trip is 70 ms, and the cloud thinks for 20 ms. A small computer beside the belt needs 160 ms. (i) Find the time for the cloud. (ii) The belt moves at 0.5 m/s. How far has the tomato moved in each case when the answer comes? (iii) The puff of air that pushes bad tomatoes out sits 0.1 m after the camera. Which one works? (6 marks)

<details><summary>Solution</summary>

**What we know:** $S = 5$ Mb, $B = 25$ Mb/s, RTT = 70 ms, cloud 20 ms, edge 160 ms, belt 0.5 m/s. **What we want:** $t = ?$, distances $= ?$

Sending takes $5 \div 25 = 0.2$ s, which is 200 ms.

$$\begin{aligned}
t &= \text{sending} + \text{RTT} + \text{thinking} &&\text{put the values in} \\
t &= 200 + 70 + 20 &&\text{add the first two} \\
t &= 270 + 20 &&\text{add} \\
t &= \mathbf{290 \text{ ms}}
\end{aligned}$$

This earns (3 marks).

$$\begin{aligned}
\text{distance} &= \text{speed} \times t &&\text{put the cloud's time in} \\
\text{distance} &= 0.5 \times 0.29 &&\text{multiply} \\
\text{distance} &= \mathbf{0.145 \text{ m}}
\end{aligned}$$

$$\begin{aligned}
\text{distance} &= \text{speed} \times t &&\text{put the edge's time in} \\
\text{distance} &= 0.5 \times 0.16 &&\text{multiply} \\
\text{distance} &= \mathbf{0.08 \text{ m}}
\end{aligned}$$

This earns (2 marks).

Only the edge works. With the cloud, the tomato is already past the puff of air (1 mark).

**Revise:** [[devops/08-cloud/06-edge-computing-and-multi-cloud|Edge Computing and Multi-Cloud]].

</details>

### (b) A farm with bad internet
<!-- q: sketch id="86b9e581" marks="5" -->

A farm has soil sensors, a water pump and an internet line that fails every day. Draw the sensors, a gateway, the pump and the cloud. Show where the decision to stop the pump is made, and what goes to the cloud. (5 marks)

<details><summary>Solution</summary>

![Sensors send readings to a gateway on the farm. The gateway starts and stops the pump. A dashed line, which may fail, carries a short summary to the cloud, and new rules come back.](../../devops/images/c559-m3-farm.svg)

**What to check in your drawing:**

- The sensors talk to the gateway, inside the farm (1 mark).
- The gateway decides, and speaks to the pump **directly** (1 mark).
- The line to the cloud is the one that may fail, and the pump doesn't depend on it (1 mark).
- Only a summary goes up (1 mark).
- Something useful comes down, such as better rules, or the cloud keeps the long history (1 mark).

**Revise:** [[devops/08-cloud/06-edge-computing-and-multi-cloud|Edge Computing and Multi-Cloud]].

</details>

### (c) Which cloud is it?
<!-- q: open id="97742ae5" marks="4" -->

Name each set-up: (i) a hospital keeps its files in its own building and its booking page in a public cloud, (ii) a shop uses one provider for its app and another for its reports. Then give one good reason and one weak reason for using two providers. (4 marks)

<details><summary>Solution</summary>

1. Hybrid cloud (1 mark).
2. Multi-cloud (1 mark).

A good reason (1 mark): the other provider has a much better service for one job, or a law or a customer asks for it. A weak one (1 mark): fear of higher prices, because you also lose the discount and pay for everything twice.

**Revise:** [[devops/08-cloud/06-edge-computing-and-multi-cloud|Edge Computing and Multi-Cloud]].

</details>

## About this mock exam

We hold no past paper for LAG-SSG 559, so this paper is our own, and the format (2 hours, any 4 of 6 questions, 15 marks each) is assumed. The three LAG-SSG 559 mocks together touch every topic on the course page. The companies, the prices and the loads are made up. Every number is checked, and every picture drawn, by `scripts/diagrams/ccmas559_mocks.py`.
