---
id: 999e8a86-e7ef-4e8f-8d47-74319a68bbe8
kind: exam
minutes: 120
choose: 4
---

# LAG-SSG 559 Mock Exam 2

This paper covers containers, object storage, secrets, replicas and shards, right-sizing and commitments, and two clouds. Sit it closed book, on paper, in one go. You need a calculator.

**Instructions:** answer **any four questions out of six**. Each question carries 15 marks, so the paper is out of 60 marks. Time allowed: **2 hours**, about 30 minutes a question. Start every calculation with the formula, and show all your working, because most of the marks are for the steps. The app counts your best four questions. The worked answers open after you hand in; mark yourself honestly against them.

Take one year as 8,760 hours and one month as 730 hours. Light travels 200 km in one millisecond in a glass fibre. 1 GB is 8,000 Mb.

## Question 1

### (a) The guest book that forgot
<!-- q: open id="209c94d0" marks="5" -->

Sade runs a database in a container. She removes the container to start a newer version, and all her data is gone. Explain what an image, a container and a volume are, why the data went, and what she should have done. (5 marks)

<details><summary>Solution</summary>

- An **image** is the packed app with everything it needs. It never changes (1 mark).
- A **container** is a running copy of an image (1 mark).
- A **volume** is storage that lives outside the container (1 mark).

The data was written inside the container, so it went away with it (1 mark). She should have kept the database's folder on a volume, and joined the same volume to the new container (1 mark).

**Revise:** [[devops/03-docker/03-docker-volumes|Docker Volumes]].

</details>

### (b) Ten versions of one app
<!-- q: open id="ada0dc60" marks="6" -->

An image has three layers: the base with 120 MB, the libraries with 180 MB, and the code with 5 MB. The team makes 10 versions, and only the code changes. How much storage do the 10 images need with shared layers? How much would they need if nothing were shared? (6 marks)

<details><summary>Solution</summary>

**What we know:** base 120 MB, libraries 180 MB, code 5 MB, 10 versions. **What we want:** size with sharing $= ?$, without $= ?$

$$\begin{aligned}
\text{shared} &= \text{base} + \text{libraries} + 10 \times \text{code} &&\text{put the values in} \\
\text{shared} &= 120 + 180 + 10 \times 5 &&\text{multiply} \\
\text{shared} &= 120 + 180 + 50 &&\text{add the first two} \\
\text{shared} &= 300 + 50 &&\text{add} \\
\text{shared} &= \mathbf{350 \text{ MB}}
\end{aligned}$$

This earns (3 marks).

$$\begin{aligned}
\text{not shared} &= 10 \times (\text{base} + \text{libraries} + \text{code}) &&\text{put the values in} \\
\text{not shared} &= 10 \times (120 + 180 + 5) &&\text{add the first two} \\
\text{not shared} &= 10 \times (300 + 5) &&\text{add in the bracket} \\
\text{not shared} &= 10 \times 305 &&\text{multiply} \\
\text{not shared} &= \mathbf{3050 \text{ MB}}
\end{aligned}$$

This earns (3 marks).

**Revise:** [[devops/03-docker/01-new-docker|Docker]].

</details>

### (c) The order of the lines
<!-- q: open id="a76f958e" marks="4" -->

One Dockerfile copies all the code first and then installs the libraries. Another copies only the list of libraries, installs them, and then copies the code. Which one builds faster after a small change in the code, and why? (4 marks)

<details><summary>Solution</summary>

The second one (1 mark). Docker keeps the result of each step, and uses it again until something before it changes (1 mark). In the first file, any change in the code comes before the installation, so the libraries are installed again every time (1 mark). In the second, the list of libraries hasn't changed, so only the last small step is done again (1 mark).

**Revise:** [[devops/03-docker/01-new-docker|Docker]].

</details>

## Question 2

### (a) Straight to the bucket
<!-- q: sketch id="6a03d1e5" marks="5" -->

A wedding site lets guests upload videos. Draw how a video reaches the storage with a presigned URL. Show the browser, the site's own server and the storage, with three numbered steps. (5 marks)

<details><summary>Solution</summary>

![A browser, a server and a storage bucket. First the browser asks the server for permission and gets a signed address. Second it sends the video straight to the storage. Third it tells the server, which checks that the file is there.](../../devops/images/c559-m2-presign.svg)

**What to check in your drawing:**

- Step 1: the browser asks the server, and gets back a signed address (1 mark).
- Step 2: the browser sends the video **straight to the storage** (1 mark), and the server isn't on that way (1 mark).
- Step 3: the browser says "done" to the server (1 mark), and the server checks that the file is really there before it saves it (1 mark).

**Revise:** [[devops/08-cloud/03-object-storage-and-direct-uploads|Object Storage and Direct Uploads]].

</details>

### (b) What does a popular video cost?
<!-- q: open id="b4e43ac5" marks="6" -->

One video has 240 MB, and 500 people watch it. The provider takes \$0.09 for each GB that goes out, and 1 GB is 1,000 MB. (i) Find the egress in GB and its cost. (ii) 50 guests upload 240 MB each. If the uploads went through the site's server, how many GB would the server have to move, in and out together? (6 marks)

<details><summary>Solution</summary>

**What we know:** 240 MB, 500 people, \$0.09 a GB, 50 uploads. **What we want:** egress $= ?$, cost $= ?$, through the server $= ?$

$$\begin{aligned}
\text{egress} &= \text{people} \times \text{size} &&\text{put the values in} \\
\text{egress} &= 500 \times 240 &&\text{multiply} \\
\text{egress} &= 120000 \text{ MB} &&\text{divide by 1000} \\
\text{egress} &= \mathbf{120 \text{ GB}}
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
\text{cost} &= \text{egress} \times \text{price} &&\text{put the values in} \\
\text{cost} &= 120 \times 0.09 &&\text{multiply} \\
\text{cost} &= \mathbf{\$10.80}
\end{aligned}$$

This earns (2 marks).

Every byte comes in once and goes out once, so it counts twice:

$$\begin{aligned}
\text{moved} &= 2 \times \text{uploads} \times \text{size} &&\text{put the values in} \\
\text{moved} &= 2 \times 50 \times 0.24 &&\text{multiply the first two} \\
\text{moved} &= 100 \times 0.24 &&\text{multiply} \\
\text{moved} &= \mathbf{24 \text{ GB}}
\end{aligned}$$

This earns (2 marks).

**Revise:** [[devops/08-cloud/03-object-storage-and-direct-uploads|Object Storage and Direct Uploads]].

</details>

### (c) Two settings that people mix up
<!-- q: open id="7d6ef0e6" marks="4" -->

The upload fails in the browser, and the server's log shows nothing wrong. A friend says "make the bucket public". Why is that the wrong medicine? What is the right one? (4 marks)

<details><summary>Solution</summary>

Public access is about who may **read** the files, from anywhere (1 mark). It would show everybody's wedding videos to the world, and the upload would still fail (1 mark). The browser stops the upload because the storage is on another address and hasn't allowed the site (1 mark). The right setting is a **CORS** rule on the bucket, which allows PUT from the site's address (1 mark).

**Revise:** [[devops/08-cloud/03-object-storage-and-direct-uploads|Object Storage and Direct Uploads]].

</details>

## Question 3

### (a) A password on the internet
<!-- q: open id="eb3cb1d4" marks="6" -->

A trainee pushes the database password to a public code repository. Ten minutes later they delete the line and push again. Is it safe now? List, in the right order, four things that the team should do. (6 marks)

<details><summary>Solution</summary>

No. The old version is still in the history, and robots read public code within minutes (2 marks). One mark for each step, in a sensible order (4 marks):

1. **Change the password at once**, so that the old one is worth nothing.
2. Look in the logs: has somebody used it?
3. Clean the history, and check that no other secret is in it.
4. Move the password to a secret manager, and add a check that stops secrets before they are pushed.

**Revise:** [[devops/06-secret-management/01-secret-management|Secret Management]].

</details>

### (b) What does the locked cupboard do?
<!-- q: open id="19088a8b" marks="5" -->

Name four things that a secret manager gives you which a file with passwords doesn't. Then say how a program gets its first permission to open the manager, without a password in its code. (5 marks)

<details><summary>Solution</summary>

Four of these (4 marks): the secrets are encrypted; each person and program can read only its own; a log shows who read what; a secret can be changed on a timetable; short-lived secrets can be made on demand.

The cloud gives the machine or the program an **identity** (a role), and the manager trusts that identity (1 mark).

**Revise:** [[devops/06-secret-management/01-secret-management|Secret Management]].

</details>

### (c) Ninety days or one hour
<!-- q: open id="a68bfc38" marks="4" -->

One team changes its database password every 90 days. Another uses a password that dies after 1 hour. A thief copies a password on its first day. How many times longer can the thief use the first one? Give one price that you pay for the short one. (4 marks)

<details><summary>Solution</summary>

**What we know:** 90 days, 24 hours a day, 1 hour. **What we want:** ratio $= ?$

$$\begin{aligned}
\text{ratio} &= \dfrac{\text{days} \times 24}{\text{short life}} &&\text{put the values in} \\
\text{ratio} &= \dfrac{90 \times 24}{1} &&\text{multiply on top} \\
\text{ratio} &= \dfrac{2160}{1} &&\text{divide} \\
\text{ratio} &= \mathbf{2160}
\end{aligned}$$

This earns (3 marks).

One price (1 mark): the secret manager must always be up, or no program gets in; or the program must know how to fetch a new password while it runs.

**Revise:** [[devops/06-secret-management/01-secret-management|Secret Management]].

</details>

## Question 4

### (a) Result day
<!-- q: open id="138183d2" marks="5" -->

An exam board shows results online. On result day there are 7,200 reads a second. One read replica can do 1,500 a second, and the board plans for 80% of that. How many replicas does it need? Would more replicas also help on the day when all the teachers enter marks? (5 marks)

<details><summary>Solution</summary>

**What we know:** 7,200 reads a second, limit 1,500, part used 0.8. **What we want:** $n = ?$

$$\begin{aligned}
\text{load for one} &= \text{limit} \times \text{part used} &&\text{put the values in} \\
\text{load for one} &= 1500 \times 0.8 &&\text{multiply} \\
\text{load for one} &= 1200
\end{aligned}$$

$$\begin{aligned}
n &= \dfrac{\text{reads a second}}{\text{load for one}} &&\text{put the values in} \\
n &= \dfrac{7200}{1200} &&\text{divide} \\
n &= \mathbf{6}
\end{aligned}$$

This earns (4 marks).

No. Entering marks is writing, and every replica must do every write (1 mark).

**Revise:** [[devops/08-cloud/04-cloud-databases|Cloud Databases]].

</details>

### (b) From seven to eight
<!-- q: open id="03193e47" marks="6" -->

Candidates are split over 7 shards by the remainder of their number. (i) Where is candidate 2315? (ii) The board adds an eighth shard. Where is the candidate now? (iii) What happens to most of the other candidates, and what kind of rule avoids it? (6 marks)

<details><summary>Solution</summary>

**What we know:** candidate 2315, first $n = 7$, then $n = 8$. **What we want:** shard $= ?$ each time

$$\begin{aligned}
\text{shard} &= \text{number} \bmod n &&\text{put the first values in} \\
\text{shard} &= 2315 \bmod 7 &&\text{take away 7 × 330, which is 2310} \\
\text{shard} &= \mathbf{5}
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
\text{shard} &= \text{number} \bmod n &&\text{put the new values in} \\
\text{shard} &= 2315 \bmod 8 &&\text{take away 8 × 289, which is 2312} \\
\text{shard} &= \mathbf{3}
\end{aligned}$$

This earns (2 marks).

Most of them must move as well, because nearly all the remainders change (1 mark). Consistent (or rendezvous) hashing moves only the new shard's own share (1 mark).

**Revise:** [[devops/08-cloud/04-cloud-databases|Cloud Databases]].

</details>

### (c) The right shelf
<!-- q: open id="c4268e4a" marks="4" -->

Choose a family of database for each, with a few words of reason: (i) the board's fee payments, (ii) who is logged in at this moment, (iii) a report over 20 years of marks, (iv) application forms whose questions change every year. (4 marks)

<details><summary>Solution</summary>

1. Relational: money must add up (1 mark).
2. In-memory or key-value: small, read by one key, and very often (1 mark).
3. Warehouse: it adds up very many old rows (1 mark).
4. Document: every form may have another shape (1 mark).

**Revise:** [[devops/08-cloud/04-cloud-databases|Cloud Databases]].

</details>

## Question 5

### (a) A machine with too much memory
<!-- q: open id="53197c0a" marks="5" -->

A machine has 32 GB of memory. In its busiest hour it uses 20% of it, and the team accepts 64%. How much memory is needed? The provider sells 8, 16 and 32 GB. Which one do you take? What else must you check before you change it? (5 marks)

<details><summary>Solution</summary>

**What we know:** 32 GB, 0.20, 0.64. **What we want:** size $= ?$

$$\begin{aligned}
\text{size} &= \text{size now} \times \dfrac{\text{busiest use}}{\text{use accepted}} &&\text{put the values in} \\
\text{size} &= 32 \times \dfrac{0.20}{0.64} &&\text{multiply on top} \\
\text{size} &= \dfrac{6.4}{0.64} &&\text{divide} \\
\text{size} &= \mathbf{10 \text{ GB}}
\end{aligned}$$

This earns (3 marks).

Take 16 GB, the next size up (1 mark). Check the processor with the same sum, because the bigger need decides (1 mark).

**Revise:** [[devops/08-cloud/05-cloud-migration-management-and-cost|Cloud Migration, Management and Cost]].

</details>

### (b) Is the promise worth it?
<!-- q: open id="832c5fb7" marks="6" -->

On demand a machine costs \$0.16 an hour. With a promise for one year it costs \$0.10 for every hour of the month. (i) From how many hours a month is the promise cheaper? (ii) The machine runs 12 hours a day for 30 days. Find both costs, and choose. (6 marks)

<details><summary>Solution</summary>

**What we know:** 0.16 and 0.10 dollars an hour, 730 h, used $12 \times 30 = 360$ h. **What we want:** hours $= ?$, costs $= ?$

$$\begin{aligned}
\text{hours} &= \dfrac{\text{committed}}{\text{on demand}} \times 730 &&\text{put the values in} \\
\text{hours} &= \dfrac{0.10}{0.16} \times 730 &&\text{divide} \\
\text{hours} &= 0.625 \times 730 &&\text{multiply} \\
\text{hours} &= \mathbf{456.25 \text{ h}}
\end{aligned}$$

This earns (3 marks).

$$\begin{aligned}
\text{on demand} &= \text{hours used} \times \text{price} &&\text{put the values in} \\
\text{on demand} &= 360 \times 0.16 &&\text{multiply} \\
\text{on demand} &= \mathbf{\$57.60}
\end{aligned}$$

$$\begin{aligned}
\text{promise} &= 730 \times \text{price} &&\text{put the value in} \\
\text{promise} &= 730 \times 0.10 &&\text{multiply} \\
\text{promise} &= \mathbf{\$73}
\end{aligned}$$

This earns (2 marks).

360 is less than 456, so stay on demand (1 mark).

**Revise:** [[devops/08-cloud/05-cloud-migration-management-and-cost|Cloud Migration, Management and Cost]].

</details>

### (c) In which order?
<!-- q: open id="20bc6219" marks="4" -->

Put these ways to cut a bill in a sensible order, and defend the place of the last one: buy a commitment; delete old snapshots; right-size; switch test machines off at night. (4 marks)

<details><summary>Solution</summary>

Delete old snapshots, switch off at night, right-size, buy a commitment (2 marks). If one pair is swapped, take one mark off.

The commitment is last because it is a promise to pay for a year or more (1 mark). If you promise before you clean up, you pay for the waste all year (1 mark).

**Revise:** [[devops/08-cloud/05-cloud-migration-management-and-cost|Cloud Migration, Management and Cost]].

</details>

## Question 6

### (a) Two clouds and a switch
<!-- q: open id="25e6f6ad" marks="6" -->

A payment company uses two clouds. Each works 99.8% of the time, and they fail separately. The switch that moves people from one to the other works 99.95% of the time. Find the availability of the whole and its downtime in a year. Compare it with one cloud alone. (6 marks)

<details><summary>Solution</summary>

**What we know:** $A = 0.998$ each, $A_{\text{switch}} = 0.9995$, one year is 8,760 h. **What we want:** $A_{\text{all}} = ?$, downtime $= ?$

$$\begin{aligned}
A_{\text{pair}} &= 1 - (1 - A)^2 &&\text{put the value in} \\
A_{\text{pair}} &= 1 - (1 - 0.998)^2 &&\text{subtract in the bracket} \\
A_{\text{pair}} &= 1 - 0.002^2 &&\text{square} \\
A_{\text{pair}} &= 1 - 0.000004 &&\text{subtract} \\
A_{\text{pair}} &= 0.999996
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
A_{\text{all}} &= A_{\text{pair}} \times A_{\text{switch}} &&\text{put the values in} \\
A_{\text{all}} &= 0.999996 \times 0.9995 &&\text{multiply} \\
A_{\text{all}} &= \mathbf{0.999496}
\end{aligned}$$

This earns (1 mark).

$$\begin{aligned}
\text{downtime} &= (1 - A_{\text{all}}) \times 8760 &&\text{put the value in} \\
\text{downtime} &= (1 - 0.999496) \times 8760 &&\text{subtract} \\
\text{downtime} &= 0.000504 \times 8760 &&\text{multiply} \\
\text{downtime} &= \mathbf{4.42 \text{ h}}
\end{aligned}$$

This earns (1 mark).

One cloud alone:

$$\begin{aligned}
\text{downtime} &= (1 - A) \times 8760 &&\text{put the value in} \\
\text{downtime} &= (1 - 0.998) \times 8760 &&\text{subtract} \\
\text{downtime} &= 0.002 \times 8760 &&\text{multiply} \\
\text{downtime} &= \mathbf{17.52 \text{ h}}
\end{aligned}$$

This earns (1 mark).

It is about four times better, and almost all of what is left comes from the switch (1 mark).

**Revise:** [[devops/08-cloud/06-edge-computing-and-multi-cloud|Edge Computing and Multi-Cloud]].

</details>

### (b) One works, one waits
<!-- q: sketch id="5793ca3e" marks="5" -->

Draw an active-passive set-up over two clouds: the people, the switch, the two clouds with an app and a database in each, and the copying of data. Mark what changes when the first cloud fails. (5 marks)

<details><summary>Solution</summary>

![People reach a switch. A full line goes to cloud 1, which serves. A dashed line goes to cloud 2, which waits. The database in cloud 1 is copied to the database in cloud 2 all the time.](../../devops/images/c559-m2-passive.svg)

**What to check in your drawing:**

- The switch stands between the people and both clouds (1 mark).
- The full line goes to cloud 1 only (1 mark).
- Both clouds have an app and a database (1 mark).
- The data is copied from cloud 1 to cloud 2 **all the time**, not after the failure (1 mark).
- When cloud 1 fails, the switch turns to cloud 2, and its database becomes the primary (1 mark).

**Revise:** [[devops/08-cloud/06-edge-computing-and-multi-cloud|Edge Computing and Multi-Cloud]].

</details>

### (c) What does the second cloud cost?
<!-- q: open id="d0f0bb74" marks="4" -->

The director says: "A second cloud is only a second bill." Name three other prices of using two clouds. Then name something cheaper that protects against the loss of one building. (4 marks)

<details><summary>Solution</summary>

Three of these (3 marks): two sets of access rules, alarms and networks to look after; people who must know both; egress for keeping the data equal; only the services that both have can be used; questions that join data from both are slow.

Two zones of one provider (1 mark).

**Revise:** [[devops/08-cloud/06-edge-computing-and-multi-cloud|Edge Computing and Multi-Cloud]].

</details>

## About this mock exam

We hold no past paper for LAG-SSG 559, so this paper is our own, and the format (2 hours, any 4 of 6 questions, 15 marks each) is assumed. The three LAG-SSG 559 mocks together touch every topic on the course page. The companies, the prices and the loads are made up. Every number is checked, and every picture drawn, by `scripts/diagrams/ccmas559_mocks.py`.
