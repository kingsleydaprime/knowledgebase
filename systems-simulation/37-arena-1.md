---
id: e381094c-6340-459c-be2f-7acb642f156c
---

# Arena 1: The Environment, Modules and Functions

**Arena is commercial simulation software from Rockwell Automation in which you build a model by dragging modules into a flowchart, with the SIMAN language running underneath.**

## Before you start
<!-- bite: 977165e6-a08b-4a4f-b45c-f32c215f72da -->

You should have read [[systems-simulation/36-output-analysis|36 — Output Analysis]] and [[systems-simulation/23-generating-random-variates|23 — Generating Random Variates]].

After this lesson you will be able to:

1. describe Arena's working areas;
2. tell a flowchart module from a data module, and say what each main module does;
3. write Arena's distribution and queue functions.

## What Arena is
<!-- bite: ba8a5074-06e2-42e8-bc68-02efc3a4d9d8 -->

[[systems-simulation/25-gpss-1|Lesson 25]] and [[systems-simulation/26-gpss-2|lesson 26]] wrote models as GPSS/H blocks. But what does a model look like in a package you click together on screen? The language underneath Arena is called **SIMAN**. You describe the life of an entity as it moves through the system, and Arena handles the clock, the event calendar and the statistics, the same jobs GPSS/H did in [[systems-simulation/25-gpss-1|lesson 25]] and [[systems-simulation/26-gpss-2|lesson 26]].

Arena is in the 2025/26 exam (the bank queue question) and the textbook, so these four lessons cover it fully. This one is the vocabulary: the screen, the modules and the functions.

## Think of it like this
<!-- bite: 25439683-8843-46d1-9793-4a98a390f0d9 -->

Think of a workshop bench laid out for a job. On the left, a rack of tools in labelled slots; in the middle, the workpiece with parts being fitted in sequence; underneath, a parts list that says how many screws and brackets the bench must hold. You take tools from the rack, you never needle the parts list itself with a hammer.

Arena's screen is that bench: templates on the project bar, the flowchart in the model window, and the spreadsheet data underneath defining resources and queues. **Where the analogy stops working.** Bench tools are passive, while Arena's SIMAN language underneath actually runs the clock and event calendar — the flowchart is a program wearing a drawing's clothes.

## Terms used in Arena
<!-- bite: 7dcc9946-e0e1-4503-a7ea-82895d61a6f8 -->

1. **SIMAN:** This is the simulation language underneath Arena's flowchart, handling the clock, calendar and statistics.
2. **Project bar:** This is the panel of module templates, such as Basic Process, that you drag from.
3. **Flowchart module:** This is a module dragged into the model window and connected, such as CREATE or PROCESS, describing the entity path.
4. **Data module:** This is a module filled in the spreadsheet or a dialog, not dragged, such as RESOURCE or QUEUE.

## Terms used in Arena: actions and state
<!-- bite: 4d710035-86b1-40d4-b07d-1d2aa66ae5db -->

5. **PROCESS action:** This is the setting that makes one module seize a resource, delay, and release it, replacing five GPSS blocks.
6. **NQ(queue):** This is the function giving the number currently waiting in a named queue, used in conditions such as balking.

## Worked example 1: finding your way round the screen
<!-- bite: 85572cd9-687f-4cdf-a21f-a36346615547 -->

**Setup.** Open a new Arena model and locate the three working areas before dragging anything.

1. **Project bar:** find the Basic Process templates — CREATE, PROCESS, DISPOSE live here.
2. **Model window:** the empty canvas where those modules will be dropped and connected into the entity path.
3. **Spreadsheet window:** select a data module later and its rows appear here; this is where RESOURCE capacity will be typed, not dragged.

## The environment
<!-- bite: 3a11f4c8-0b27-4693-8e21-24ab28b48a5e -->

1. **Project bar:** the panels of modules, called templates: Basic Process, Advanced Process, Advanced Transfer and Flow Process, plus the Reports and Navigate panels.
2. **Model window:** where you drop and connect flowchart modules.
3. **Spreadsheet (data) window:** a row-and-column view of the selected module, and where data modules are filled in.

## Seeing worked example 1
<!-- bite: 5623d136-a991-4f4e-83d2-d7a3d996c3ce -->

![The three Arena working areas side by side: the project bar holding module templates such as Basic Process, the model window where flowchart modules are dropped and connected, and the spreadsheet data window where data modules such as RESOURCE and QUEUE are filled in.](images/ss-35-arena-screen.svg)

## Worked example 2: classifying the bank's modules
<!-- bite: 280f1995-d48c-45c6-8a12-c608bf985a60 -->

**Setup.** Sort the bank model's pieces into Arena's two kinds before building anything.

1. **Flowchart (dragged, connected):** CREATE brings customers in, PROCESS serves them, DISPOSE removes them — the path an entity follows.
2. **Data (filled, never dragged):** RESOURCE defines the teller and capacity $1$; QUEUE defines the waiting line the PROCESS uses.

## Worked example 2 continued: flowchart modules and data modules
<!-- bite: 1c7ab7c4-2103-4add-aca3-f8c57d93a75d -->

1. **Flowchart modules** are dragged into the model window and connected: CREATE, PROCESS, DISPOSE, DECIDE and so on. They describe the path entities follow.
2. **Data modules** are not dragged; you fill them in the spreadsheet or a dialog: ENTITY, RESOURCE, QUEUE, VARIABLE. They define the things the flowchart uses.

## Seeing worked example 2
<!-- bite: fcab1de7-73ba-4b01-b1ad-0675d2c314c0 -->

![Arena modules in two kinds: flowchart modules are dragged into the model window and connected to describe the entity path, such as CREATE, PROCESS and DECIDE, while data modules are filled in the spreadsheet or a dialog, such as RESOURCE, QUEUE and VARIABLE.](images/ss-35-modules.svg)

## The main modules
<!-- bite: 5406d630-dc71-4d2b-85a6-6077113eb008 -->

| Module | What it does |
| --- | --- |
| CREATE | Creates entities and brings them into the model in a pattern. Without it nothing happens |
| DISPOSE | Removes entities once they have finished |
| PROCESS | An entity goes through an activity, usually using a resource |
| DECIDE | Sends an entity down one of several paths, by probability or by a condition |
| BATCH | Groups entities together before they continue, like a kit of parts |
| SEPARATE | Copies an entity into several, or splits a batched one back up |
| ASSIGN | Gives values to variables and attributes |
| RECORD | Captures and tabulates custom statistics, such as a count or a tally |
| ENTITY, RESOURCE, QUEUE, VARIABLE | Data modules: entity types and pictures, servers and their capacity, waiting lines, and variables |

A GPSS comparison helps: CREATE is GENERATE, DISPOSE is TERMINATE, and one PROCESS module does the QUEUE, SEIZE, DEPART, ADVANCE and RELEASE of a single-server queue.

## Worked example 3: writing two functions from scratch
<!-- bite: b4c48e3e-b22c-49bc-a8ab-94e90a7da868 -->

**Formula.** EXPO takes the mean: mean gap $= 60/\lambda$ minutes for $\lambda$ per hour. Triangular mean $= (\min + \text{mode} + \max)/3$.

**Knowns:** arrivals at $20$ per hour; a service time triangular with minimum $1$, most likely $4$, maximum $7$ minutes. **Want:** both expressions and the triangular mean $=?$

## Worked example 3 continued: the functions
<!-- bite: 65d4bd75-7b56-4da2-a839-3cd16bc70d6a -->

Distributions ([[systems-simulation/23-generating-random-variates|lesson 23]]):

1. **EXPO(mean):** exponential with that mean.
2. **UNIF(min, max):** uniform.
3. **NORM(mean, sd):** normal.
4. **TRIA(min, mode, max):** triangular.
5. **DISC(cumulative probability, value, ...):** an empirical table.

Model state:

1. **NQ(queue name):** the number currently waiting in that queue.
2. **MN(...)** and **MX(...):** the minimum and maximum of their arguments.

## Seeing worked example 3
<!-- bite: a93a90ab-0480-4285-9596-a33f9eae3551 -->

![Arena distribution functions with fresh numbers: EXPO(3) is an exponential gap of mean 3 minutes for arrivals at 20 per hour, TRIA(1, 4, 7) has mean 4 minutes, and DISC lists cumulative probabilities with their values such as 0.2 with 40, 0.7 with 50 and 1.0 with 60.](images/ss-35-functions.svg)

**Put in the values:** EXPO$(60/20) = $ `EXPO(3)` minutes; TRIA$(1, 4, 7)$ with mean $(1 + 4 + 7)/3 = \mathbf{4}$ minutes.

## Worked example 4: translating the drill from GPSS
<!-- bite: e826755a-a8df-4482-b163-0852fc2aa8fb -->

**Setup.** Translate the [[systems-simulation/26-gpss-2|lesson 26]] drill model block by block.

1. `GENERATE 15,4.5` becomes **CREATE** with EXPO-style arrivals — here kept as the same pattern in the CREATE's time-between-arrivals setting.
2. `QUEUE, SEIZE, DEPART, ADVANCE 13.5,3, RELEASE` becomes one **PROCESS** module, action Seize, Delay, Release, the drill resource, delay $13.5 \pm 3$.
3. `TERMINATE 1` becomes **DISPOSE**, and the run count moves to replication parameters ([[systems-simulation/39-arena-3|lesson 39]]).

## Seeing worked example 4
<!-- bite: a419df79-62bc-499e-aab3-6b369f839dec -->

![Translating a GPSS/H queue into Arena: GENERATE becomes CREATE, the five-block heart QUEUE, SEIZE, DEPART, ADVANCE and RELEASE becomes one PROCESS module set to Seize, Delay, Release, and TERMINATE becomes DISPOSE.](images/ss-35-gpss-map.svg)

## Common pitfalls
<!-- bite: bb2e6bea-66e6-4052-82ad-cdaf95bea57b -->

1. **Looking for RESOURCE in the flowchart panel.** It is a data module, filled in the spreadsheet.
2. **EXPO with a rate.** EXPO takes the mean.
3. **TRIA in the wrong order.** It is minimum, most likely, maximum.
4. **Dragging a RESOURCE into the flowchart.** Resources are data modules filled in the spreadsheet (worked example 2); the flowchart only references them.
5. **One PROCESS action missing.** Seize without Release (or Delay without Seize) silently changes the queue; the full Seize, Delay, Release triple is the single‑server pattern.
6. **Writing EXPO with the rate.** EXPO(20) for $20$ arrivals per hour means a $20$‑minute mean gap; convert to minutes first (worked example 3).

Next lesson looks under Arena's hood: how it moves time, the five states an entity can be in, and the activity diagram you draw before building.

## Limits: the screen is a language, not just a drawing
<!-- bite: a075dbc6-ad2f-4f73-8f2f-c68888ba46d0 -->

- **Dragging is not simulating.** Modules connected in the window still need their data modules, expressions and run parameters filled correctly ([[systems-simulation/39-arena-3|lesson 39]]).
- **Functions hide distributions.** EXPO and TRIA generate times internally; wrong means enter exactly as easily here as in GPSS operands.
- **Vocabulary travels, syntax does not.** GPSS concepts (entities, resources, queues) carry over, but block names and settings must be relearned per package — [[systems-simulation/41-slx|lesson 41]]–[[systems-simulation/43-extend|lesson 43]] make the same point for other tools.

## Check your understanding
<!-- bite: c6627a52-aa79-47d0-8ce7-989507c83394 -->

Try each one before you open the answer.

1. <!-- q: mcq id="b0bbf327" -->
   Which of these is a data module rather than a flowchart module?

   - [ ] CREATE
   - [ ] DECIDE
   - [x] RESOURCE
   - [ ] DISPOSE

   <details><summary>Answer</summary>

   RESOURCE. Data modules (ENTITY, RESOURCE, QUEUE, VARIABLE) are filled in the spreadsheet, not dragged into the flowchart.

   </details>

2. <!-- q: mcq id="cce0631d" -->
   Which module sends 7% of passengers one way and 93% another?

   - [ ] PROCESS
   - [x] DECIDE
   - [ ] SEPARATE
   - [ ] ASSIGN

   <details><summary>Answer</summary>

   DECIDE, using a probability. It can also decide by a condition.

   </details>

3. <!-- q: exact id="c8498b28" answer="TRIA(2,5,9)" accept="TRIA(2, 5, 9)|tria(2,5,9)" -->
   Write the Arena expression for a triangular service time with minimum 2, most likely 5 and maximum 9 minutes.

   <details><summary>Answer</summary>

   TRIA(2, 5, 9): minimum, most likely (mode), maximum.

   </details>

4. <!-- q: exact id="2034886f" answer="EXPO(4)" accept="EXPO(4.0)|expo(4)" -->
   Customers arrive as a Poisson process at 15 per hour. Write the Arena expression for the time between arrivals, in minutes.

   <details><summary>Answer</summary>

   EXPO(4). Poisson arrivals have exponential gaps, the mean gap is 60 ÷ 15 = 4 minutes, and EXPO takes the mean.

   </details>

5. <!-- q: open id="cd8b2522" -->
   Which single Arena module replaces GPSS's QUEUE, SEIZE, DEPART, ADVANCE and RELEASE, and how is it set up for that?

   <details><summary>Answer</summary>

   PROCESS, with its action set to Seize, Delay, Release. It joins the queue, seizes the resource, delays for the service time and releases the resource, collecting the waiting and utilisation statistics as it goes.

   </details>

## Check your understanding: worked problems
<!-- bite: 1ab2a253-db57-4d24-91d2-94a0f78adb5b -->

Write the function or name the module from the case itself first.

1. <!-- q: exact id="07f3a627" answer="EXPO(2.4)" accept="EXPO(2.4)|expo(2.4)" -->
   Customers arrive as a Poisson process at $25$ per hour. Write the Arena expression for the time between arrivals, in minutes.

   <details><summary>Answer</summary>

   Mean gap $= 60/25 = 2.4$ minutes, and EXPO takes the mean: `EXPO(2.4)`.

   </details>

2. <!-- q: exact id="3ef4f4f5" answer="4" -->
   A service time is TRIA$(1, 4, 7)$ minutes. What is its mean, in minutes?

   <details><summary>Answer</summary>

   Formula: triangular mean $= (1 + 4 + 7)/3 = 12/3 = \mathbf{4}$ minutes.

   </details>

3. <!-- q: mcq id="4d062c86" -->
   A kit must be assembled from three parts arriving separately. Which module groups the entities together before they continue?

   - [ ] DECIDE
   - [x] BATCH
   - [ ] ASSIGN
   - [ ] RECORD

   <details><summary>Answer</summary>

   BATCH groups entities into one continuing entity (the kit); SEPARATE would split it back up afterwards.

   </details>

4. <!-- q: open id="06b1d0a0" -->
   Translate this GPSS single‑server pattern into Arena modules: GENERATE arrivals, QUEUE Line, SEIZE Bay, DEPART Line, ADVANCE wash time, RELEASE Bay, TERMINATE.

   <details><summary>Answer</summary>

   CREATE (arrivals) → PROCESS with action Seize, Delay, Release, the Bay resource with capacity $1$, delay the wash time (its queue collects the waiting statistics) → DISPOSE. The five GPSS blocks collapse into the one PROCESS as in worked example 4, with TERMINATE becoming DISPOSE and the stop count moving to run setup.

   </details>

## Before moving on
<!-- bite: 01cfec6d-77a8-434b-bd32-0e64752ef6a0 -->

You can describe Arena's screen, its modules and its functions. **Next:** [[systems-simulation/38-arena-2|38 — Arena 2]]: how time works inside Arena.

## Related
<!-- bite: 63831829-f8a5-4bf3-987d-6a43af9fca83 -->

- Previous: [[systems-simulation/36-output-analysis|36 — Output Analysis]] — replications, intervals and warm-up.
- [[systems-simulation/index|Systems simulation map]]

## About this lesson
<!-- bite: 4e754a54-3709-45b2-9e88-a48852476e78 -->

**Level:** Beginner. **Covers:** what Arena is, its working areas, flowchart and data modules, the main modules, and its functions.

**Where it sits:** part 1 of 4 on Arena.

**Source:** the author's own SSG 517 study notes, section 8.

Brought to standard on 2026-12-14: a question opening line, an everyday-picture bite and numbered terms lists; four worked examples (locating the three working areas, classifying the bank's modules, writing EXPO/TRIA functions with fresh numbers, and translating the GPSS drill into Arena) each pictured from `scripts/diagrams/systems_simulation.py` — this also pictures the previously pictureless lesson; pitfalls extended from three to six, a limits bite, a Previous link in Related, and a worked-problems quiz taking the lesson from 5 to 9 questions.
