---
id: 1ccc6a23-7c2f-4eec-99fb-cc98d70dab92
kind: exam
minutes: 120
choose: 4
---

# LAG-SSG 559 Mock Exam 1

This paper covers who looks after what in a cloud, virtual machines, availability, moving an app, content delivery, and building with code. Sit it closed book, on paper, in one go. You need a calculator.

**Instructions:** answer **any four questions out of six**. Each question carries 15 marks, so the paper is out of 60 marks. Time allowed: **2 hours**, about 30 minutes a question. Start every calculation with the formula, and show all your working, because most of the marks are for the steps. The app counts your best four questions. The worked answers open after you hand in; mark yourself honestly against them.

Take one year as 8,760 hours and one month as 730 hours. Light travels 200 km in one millisecond in a glass fibre. 1 GB is 8,000 Mb.

## Question 1

### (a) Who looks after it?
<!-- q: open id="821be6b1" marks="6" -->

A bakery can run its shop in three ways: on a rented virtual machine (IaaS), on a platform that takes only its code (PaaS), or with a ready online shop (SaaS). For each of these jobs, say in which of the three ways the bakery must do it by itself: (i) patching the operating system, (ii) writing the program, (iii) deciding who in the bakery may see the orders. (6 marks)

<details><summary>Solution</summary>

- Patching the operating system: only with IaaS. With the other two the provider does it (2 marks).
- Writing the program: with IaaS and PaaS. With SaaS the program is ready (2 marks).
- Deciding who may see the orders: in **all three**. Your data and your access rules are always yours (2 marks).

**Revise:** [[devops/08-cloud/01-cloud-fundamentals|Cloud Fundamentals]].

</details>

### (b) Reading the bill
<!-- q: open id="d8104ce2" marks="5" -->

The bakery rents two virtual machines at \$0.05 an hour for the whole month. It keeps 500 GB of pictures at \$0.02 a GB, and 300 GB go out to customers at \$0.09 a GB. Find the bill for the month. (5 marks)

<details><summary>Solution</summary>

**What we know:** 2 machines, 730 h, \$0.05; 500 GB at \$0.02; 300 GB at \$0.09. **What we want:** cost $= ?$

$$\begin{aligned}
\text{cost} &= \text{machines} + \text{storage} + \text{egress} &&\text{put the values in} \\
\text{cost} &= 2 \times 730 \times 0.05 + 500 \times 0.02 + 300 \times 0.09 &&\text{multiply the first two} \\
\text{cost} &= 1460 \times 0.05 + 500 \times 0.02 + 300 \times 0.09 &&\text{work out the machines} \\
\text{cost} &= 73 + 500 \times 0.02 + 300 \times 0.09 &&\text{work out the storage} \\
\text{cost} &= 73 + 10 + 300 \times 0.09 &&\text{work out the egress} \\
\text{cost} &= 73 + 10 + 27 &&\text{add the first two} \\
\text{cost} &= 83 + 27 &&\text{add} \\
\text{cost} &= \mathbf{\$110}
\end{aligned}$$

One mark for each of the three parts, one for the formula and one for the answer (5 marks).

**Revise:** [[devops/08-cloud/01-cloud-fundamentals|Cloud Fundamentals]].

</details>

### (c) The open door
<!-- q: open id="0c76d27b" marks="4" -->

A newspaper writes that "the cloud was hacked", because strangers could read the bakery's customer list. In truth the storage bucket was set to public. Whose fault is it, and what is this rule called? Give two things that the bakery should do so that it doesn't happen again. (4 marks)

<details><summary>Solution</summary>

The bakery's (1 mark). It is the **shared responsibility model**: the provider secures the cloud, and you secure what you put in it (1 mark).

Any two (2 marks): block public access for the whole account; give each program only the rights it needs; let a policy check for public storage by itself; keep an audit log and an alarm.

**Revise:** [[devops/08-cloud/01-cloud-fundamentals|Cloud Fundamentals]].

</details>

## Question 2

### (a) Twenty-four sleepy servers
<!-- q: open id="9c922500" marks="5" -->

A university has 24 small servers. Each one is busy for only 6% of what a server can do. They are turned into virtual machines on servers of the same size, and nobody wants a server to be more than 72% busy. How many servers are enough? Why should the university buy one more than that? (5 marks)

<details><summary>Solution</summary>

**What we know:** 24 servers, 0.06 each, limit 0.72. **What we want:** $n = ?$

$$\begin{aligned}
n &= \dfrac{\text{servers} \times \text{use}}{\text{use accepted}} &&\text{put the values in} \\
n &= \dfrac{24 \times 0.06}{0.72} &&\text{multiply on top} \\
n &= \dfrac{1.44}{0.72} &&\text{divide} \\
n &= \mathbf{2}
\end{aligned}$$

This earns (4 marks).

With one more, the virtual machines can move over when a server dies or needs repair (1 mark).

**Revise:** [[devops/00-the-physical-layer/02-virtualisation-and-hypervisors|Virtualisation and Hypervisors]].

</details>

### (b) Two ways to pack
<!-- q: sketch id="11d6ef2d" marks="5" -->

Draw two towers side by side: three apps in virtual machines, and three apps in containers, each on one physical server. Label every layer. Say which tower starts faster, and which one keeps strangers apart better. (5 marks)

<details><summary>Solution</summary>

![Two towers on a physical server. On the left a hypervisor carries three guest systems with one app each. On the right one operating system and a container engine carry three apps.](../../devops/images/c559-m1-stack.svg)

**What to check in your drawing:**

- Virtual machines: hardware, then the hypervisor (1 mark), then a whole guest operating system under **each** app (1 mark).
- Containers: hardware, then **one** operating system with a container engine, then the apps (1 mark).

Containers start faster, because no operating system has to boot (1 mark). Virtual machines keep strangers apart better, because each one has its own kernel (1 mark).

**Revise:** [[devops/00-the-physical-layer/02-virtualisation-and-hypervisors|Virtualisation and Hypervisors]].

</details>

### (c) More promised than there is
<!-- q: open id="de76c7f9" marks="5" -->

A provider's server has 64 cores. The provider sells 4 virtual processors for each core. (i) How many virtual processors does it sell? (ii) One evening 90 of them want to work at the same moment. How many must wait? (iii) What does a customer see on the machine, and why does the provider do this at all? (5 marks)

<details><summary>Solution</summary>

**What we know:** 64 cores, 4 for each core, 90 want to work. **What we want:** sold $= ?$, waiting $= ?$

$$\begin{aligned}
\text{sold} &= \text{cores} \times 4 &&\text{put the value in} \\
\text{sold} &= 64 \times 4 &&\text{multiply} \\
\text{sold} &= \mathbf{256}
\end{aligned}$$

$$\begin{aligned}
\text{waiting} &= \text{wanting} - \text{cores} &&\text{put the values in} \\
\text{waiting} &= 90 - 64 &&\text{subtract} \\
\text{waiting} &= \mathbf{26}
\end{aligned}$$

Those earn (3 marks). The customer sees **steal time**: the machine is ready to work, but its turn hasn't come (1 mark). The provider does it because most machines are idle most of the time, so sharing makes them cheap (1 mark).

**Revise:** [[devops/00-the-physical-layer/02-virtualisation-and-hypervisors|Virtualisation and Hypervisors]].

</details>

## Question 3

### (a) A database for a pharmacy
<!-- q: open id="be9af159" marks="6" -->

A pharmacy's database runs on one machine that works 99% of the time. How many hours a year is it down? A standby in another zone works 99% of the time too, and they fail separately. Find the availability of the pair, and its downtime. (6 marks)

<details><summary>Solution</summary>

**What we know:** $A = 0.99$, one year is 8,760 h. **What we want:** downtime $= ?$, $A_{\text{pair}} = ?$

$$\begin{aligned}
\text{downtime} &= (1 - A) \times \text{time} &&\text{put the values in} \\
\text{downtime} &= (1 - 0.99) \times 8760 &&\text{subtract} \\
\text{downtime} &= 0.01 \times 8760 &&\text{multiply} \\
\text{downtime} &= \mathbf{87.6 \text{ h}}
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
A_{\text{pair}} &= 1 - (1 - A)^2 &&\text{put the value in} \\
A_{\text{pair}} &= 1 - (1 - 0.99)^2 &&\text{subtract in the bracket} \\
A_{\text{pair}} &= 1 - 0.01^2 &&\text{square} \\
A_{\text{pair}} &= 1 - 0.0001 &&\text{subtract} \\
A_{\text{pair}} &= \mathbf{0.9999}
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
\text{downtime} &= (1 - A_{\text{pair}}) \times \text{time} &&\text{put the values in} \\
\text{downtime} &= (1 - 0.9999) \times 8760 &&\text{subtract} \\
\text{downtime} &= 0.0001 \times 8760 &&\text{multiply} \\
\text{downtime} &= \mathbf{0.876 \text{ h}}
\end{aligned}$$

This earns (2 marks).

**Revise:** [[devops/08-cloud/04-cloud-databases|Cloud Databases]].

</details>

### (b) Nine hours of orders
<!-- q: open id="95df64dc" marks="4" -->

The pharmacy gets 350 orders an hour. Its only backup is made at 01:00, and at 10:00 somebody deletes the orders table. How many orders are lost? Why doesn't the standby save them? What should be switched on? (4 marks)

<details><summary>Solution</summary>

**What we know:** 350 orders an hour, a gap of 9 h. **What we want:** lost $= ?$

$$\begin{aligned}
\text{lost} &= \text{rate} \times \text{gap} &&\text{put the values in} \\
\text{lost} &= 350 \times 9 &&\text{multiply} \\
\text{lost} &= \mathbf{3150}
\end{aligned}$$

This earns (2 marks).

The standby copies the deletion too, in a moment (1 mark). Switch on point-in-time recovery, which also saves the log of changes every few minutes (1 mark).

**Revise:** [[devops/08-cloud/04-cloud-databases|Cloud Databases]].

</details>

### (c) When the cable is cut
<!-- q: open id="5e041149" marks="5" -->

A blood bank and a news site each keep copies of their data in two cities. The cable between the cities is cut. State the choice that each of them must make, choose for each one, and give your reason. (5 marks)

<details><summary>Solution</summary>

While the cable is cut, a database must choose between **consistency** (everybody sees the same data) and **availability** (everybody gets an answer) (1 mark).

- Blood bank: consistency. The same bag mustn't be promised to two patients, so one city must wait or phone (2 marks).
- News site: availability. A story that is one minute old hurts nobody (2 marks).

**Revise:** [[devops/08-cloud/04-cloud-databases|Cloud Databases]].

</details>

## Question 4

### (a) Four things in an office
<!-- q: open id="bfe699b6" marks="5" -->

A travel office moves to the cloud. Choose one of the seven ways for each, and give a reason: (i) a program for fax messages that nobody opened for two years, (ii) its own mail server, (iii) the booking app, which must be out of the building in three weeks, (iv) a passport scanner program that only works beside the scanner. Then name the way in which you change just one part, such as the database, during the move. (5 marks)

<details><summary>Solution</summary>

1. Retire: nobody uses it (1 mark).
2. Repurchase: hosted mail is ready to buy (1 mark).
3. Rehost: there is no time to change anything (1 mark).
4. Retain: it must stay beside the scanner (1 mark).

Changing one part on the way is **replatforming** (1 mark).

**Revise:** [[devops/08-cloud/05-cloud-migration-management-and-cost|Cloud Migration, Management and Cost]].

</details>

### (b) Copying the tickets
<!-- q: open id="b27c8cd8" marks="6" -->

The office has 540 GB of old tickets. Its line is 50 Mb/s, and the copy may use 75% of it. How many hours does the copy take? The manager divides 540 by 50 and says "about eleven seconds". What did they mix up? (6 marks)

<details><summary>Solution</summary>

**What we know:** 540 GB, $B = 50$ Mb/s, $u = 0.75$. **What we want:** $t = ?$

$$\begin{aligned}
D &= \text{gigabytes} \times 8000 &&\text{put the value in} \\
D &= 540 \times 8000 &&\text{multiply} \\
D &= 4320000 \text{ Mb}
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
t &= \dfrac{D}{B \times u} &&\text{put the values in} \\
t &= \dfrac{4320000}{50 \times 0.75} &&\text{multiply below} \\
t &= \dfrac{4320000}{37.5} &&\text{divide} \\
t &= 115200 \text{ s} &&\text{divide by 3600} \\
t &= \mathbf{32 \text{ h}}
\end{aligned}$$

This earns (3 marks).

The units: the line is in mega**bits** a second, not giga**bytes** (1 mark).

**Revise:** [[devops/08-cloud/05-cloud-migration-management-and-cost|Cloud Migration, Management and Cost]].

</details>

### (c) The night of the move
<!-- q: open id="6008cef0" marks="4" -->

The booking app moves on Saturday night. Explain (i) why somebody lowers the TTL of its DNS record on Friday, and (ii) why going back is easy at midnight and hard at noon on Sunday. (4 marks)

<details><summary>Solution</summary>

1. The TTL says how long phones and browsers remember the old address (1 mark). With a short one, they ask again soon and find the new place within a minute or so (1 mark).
2. At midnight both databases hold the same data, so you only point the app back (1 mark). By noon new bookings are saved only in the new place. Going back would lose them, unless they are copied back first (1 mark).

**Revise:** [[devops/08-cloud/05-cloud-migration-management-and-cost|Cloud Migration, Management and Cost]].

</details>

## Question 5

### (a) From Abuja to Frankfurt
<!-- q: open id="756729cf" marks="6" -->

A video school has its server in Frankfurt, 4,600 km from Abuja. (i) Find the shortest possible round-trip time. (ii) The school puts a CDN in front. The near store answers in 12 ms, a miss needs 130 ms more, and the hit ratio is 0.85. Find the average wait. (6 marks)

<details><summary>Solution</summary>

**What we know:** $d = 4600$ km, $v = 200$ km/ms; $t_e = 12$ ms, $t_o = 130$ ms, $h = 0.85$. **What we want:** $t = ?$, $t_{\text{avg}} = ?$

$$\begin{aligned}
t &= \dfrac{2d}{v} &&\text{put the values in} \\
t &= \dfrac{2 \times 4600}{200} &&\text{multiply on top} \\
t &= \dfrac{9200}{200} &&\text{divide} \\
t &= \mathbf{46 \text{ ms}}
\end{aligned}$$

This earns (3 marks).

$$\begin{aligned}
t_{\text{avg}} &= t_e + (1 - h) \times t_o &&\text{put the values in} \\
t_{\text{avg}} &= 12 + (1 - 0.85) \times 130 &&\text{subtract in the bracket} \\
t_{\text{avg}} &= 12 + 0.15 \times 130 &&\text{multiply} \\
t_{\text{avg}} &= 12 + 19.5 &&\text{add} \\
t_{\text{avg}} &= \mathbf{31.5 \text{ ms}}
\end{aligned}$$

This earns (3 marks).

**Revise:** [[devops/08-cloud/06-edge-computing-and-multi-cloud|Edge Computing and Multi-Cloud]].

</details>

### (b) A hit and a miss
<!-- q: sketch id="9c666c41" marks="5" -->

Draw a student, the near store of a CDN, and the origin. Show with numbered arrows what happens the first time that a picture is asked for (a miss), and the second time (a hit). (5 marks)

<details><summary>Solution</summary>

![A student, a near store and an origin in a row. On a miss the request goes to the store, on to the origin, back to the store, and back to the student. On a hit it goes only to the store and back.](../../devops/images/c559-m1-cdn.svg)

**What to check in your drawing:**

- The student always asks the near store, not the origin (1 mark).
- On a miss, the store asks the origin (1 mark), and gets the picture back (1 mark).
- The store **keeps a copy**, and answers the student (1 mark).
- On a hit, nothing goes to the origin (1 mark).

**Revise:** [[devops/08-cloud/06-edge-computing-and-multi-cloud|Edge Computing and Multi-Cloud]].

</details>

### (c) What must not be kept?
<!-- q: open id="3d5af6ae" marks="4" -->

The school also lets the CDN keep the page "My marks". On Monday Ada sees Bola's marks. Explain how that happened, and how to stop it. Name one thing on the site that the CDN should keep. (4 marks)

<details><summary>Solution</summary>

Bola opened the page first, and the store kept that answer (1 mark). Ada asked for the same address, so it was a hit, and the store gave out Bola's page (1 mark).

Send personal pages with `Cache-Control: private, no-store`, so that no shared store keeps them (1 mark). It should keep files that are the same for everybody, such as the logo or the videos (1 mark).

**Revise:** [[devops/08-cloud/06-edge-computing-and-multi-cloud|Edge Computing and Multi-Cloud]].

</details>

## Question 6

### (a) Three terms that look alike
<!-- q: open id="05c39cf4" marks="5" -->

Explain continuous integration, continuous delivery and continuous deployment, and say what makes the last two different. (5 marks)

<details><summary>Solution</summary>

- **Continuous integration**: everybody joins their code to the shared code often, and each time it is built and tested by itself (2 marks).
- **Continuous delivery**: every change that passes is ready to go live, and a **person** presses the button (1 mark).
- **Continuous deployment**: every change that passes goes live by itself (1 mark).

The difference is the button: a person decides, or nobody has to (1 mark).

**Revise:** [[devops/05-ci-cd/01-ci-cd-concepts|CI/CD Concepts]].

</details>

### (b) Machines from a text file
<!-- q: open id="f38352ac" marks="6" -->

A team describes its servers in Terraform files. Say what `terraform init`, `terraform plan` and `terraform apply` do. What is the state file for, and why should it lie in a shared, locked place? (6 marks)

<details><summary>Solution</summary>

- `init` downloads what Terraform needs to talk to the provider (1 mark).
- `plan` shows what would be made, changed or destroyed, and does nothing (1 mark).
- `apply` makes the real machines match the files (1 mark).

The state file remembers which real thing belongs to which line of the code (1 mark). It is shared so that the whole team works from the same memory (1 mark), and locked so that two people can't apply at the same time and spoil it (1 mark).

**Revise:** [[devops/09-infrastructure-as-code/01-provisioning-and-terraform|Provisioning and Terraform]].

</details>

### (c) One line in red
<!-- q: open id="9e981f6f" marks="4" -->

A colleague changed only the name of a database in the file. The plan now says "1 to add, 0 to change, 1 to destroy". What is about to happen? What should the team do? (4 marks)

<details><summary>Solution</summary>

For this change Terraform can't rename the database. It will delete it and make a new, **empty** one (2 marks).

Don't apply (1 mark). Undo the change, or tell Terraform that it is the same database under a new name, and protect the database against deletion. A tested backup must exist in any case. One of these is enough (1 mark).

**Revise:** [[devops/09-infrastructure-as-code/01-provisioning-and-terraform|Provisioning and Terraform]].

</details>

## About this mock exam

We hold no past paper for LAG-SSG 559, so this paper is our own, and the format (2 hours, any 4 of 6 questions, 15 marks each) is assumed. The three LAG-SSG 559 mocks together touch every topic on the course page. The companies, the prices and the loads are made up. Every number is checked, and every picture drawn, by `scripts/diagrams/ccmas559_mocks.py`.
