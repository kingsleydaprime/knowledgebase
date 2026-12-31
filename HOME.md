---
title: Kingsley's Knowledge Base
---

> **software · infrastructure · security · hardware · ML · engineering · CS theory**
>
> ~1,500 course notes, ~1.7 million words, across 45 domains.

**This started as my notes. It has become something closer to a course library** — 45 domains, most of them written as sequenced courses with prerequisites, worked derivations, runnable labs and practice with hidden answers, rather than as a pile of things I looked up.

It is still mine, and it still says so. The honest labels stayed: where a topic was read rather than built, the folder says so on its own front page. Where a number is a guess rather than a measurement, it is marked. What changed is that the material is now written to be **worked through by someone who is not me**.

Docs already exist. This is the layer underneath them: the mental models, the failure modes, and the things that only make sense once you have broken them yourself.

---

## Start here

🕶️ **[[PRIMETECHIE|The Primetechie Path]]** — the spine of the whole vault. A tiered progression from _"it works on my machine, and I know why"_ to the engineer everyone escalates to, with gates in all four disciplines. **Every gate is something you can demonstrate, not something you have read.** If you want an order to do all this in, start here.

🎯 **[[INTERVIEW|Interview Prep]]** — every domain has a bank: the question, what a strong answer covers, and the detail that separates memorised from understood.

🛠️ **[[project-ideas|Project Ideas]]** — notes are a map; this is the territory. Tiered builds across every column, tied to the notes each one exercises.

📐 **[[COURSE-STANDARD|The Course Standard]]** — what a lesson here is supposed to do, and how the newer courses are held to it.

🔎 **[[useful-resources/index|Useful Resources]]** — websites, tools, courses, prompts, skills, and other useful discoveries, saved with enough context to find and evaluate them again.

---

## The seven columns

|  |  |  |
| --- | --- | --- |
| 📱 **Mobile** | [[mobile/index\|Mobile]] · [[languages/08-swift/index\|Swift]] · [[languages/09-kotlin/index\|Kotlin]] | the OS can kill your process — everything else follows from that |
| 💻 **Software** | [[backend/index\|Backend]] · [[dsa/index\|DSA]] · [[architecture/index\|Architecture]] · [[languages/01-java/index\|Java]] · [[ai-engineering/index\|AI Engineering]] | backends, systems, algorithms, building on pre-trained models |
| ☁️ **Infrastructure** | [[devops/index\|DevOps]] · [[networking/index\|Networking]] · [[databases/index\|Databases]] · [[data-engineering/index\|Data Engineering]] | Linux → containers → orchestration → CI/CD → observability → pipelines |
| 🔐 **Security** | [[cybersecurity/index\|Cybersecurity]] | offence _and_ defence — you cannot do one well without the other |
| ⛓️ **Web3** | [[web3/index\|Web3 & Blockchain]] · [[languages/15-solidity/index\|Solidity]] | the chain, the EVM, Solidity, security — **and an honest assessment of where it does not apply** |
| 🔌 **Hardware** | [[hardware/index\|Hardware & Embedded]] · [[embedded/index\|Embedded Systems]] · [[assembly/index\|Assembly]] · [[machine-code/index\|Machine Code]] · [[control-theory/index\|Control Theory]] · [[continuum-mechanics/index\|Continuum Mechanics]] | electricity → embedded → RF → a board that physically exists, and the physical systems around it |
| 🧠 **ML & Data** | [[machine-learning/index\|Machine Learning]] · [[data-science/index\|Data Science]] · [[data-analysis/index\|Data Analysis]] · [[data-engineering/index\|Data Engineering]] · [[operations-research/index\|Operations Research]] | training models, and turning data into decisions and pipelines |

**AI sits in two columns on purpose.** _Using_ a model is software engineering — APIs, retries, schemas, evals, cost. _Training_ one is not: its foundation is linear algebra, calculus and probability, and its failure modes are leakage, overfitting and drift rather than bugs. That is why [[machine-learning/index|Machine Learning]], [[data-science/index|Data Science]] and [[ai-engineering/index|AI Engineering]] are separate subjects.

Most engineering vaults are column one with a bit of column two. The point of this one is the boundaries — being the person who follows a problem from a web request down to a voltage rail, or from a dashboard back to a leaked feature, instead of handing it off at the edge of a job title.

---

## The foundations — the CS spine

**The largest section, and the one everything else assumes.**

**If you are new to programming:** [[programming-fundamentals/index|programming-fundamentals/]]. It assumes nothing, and everything else here assumed it.
**If you can already program:** [[dsa/index|dsa/]] and [[networking/index|networking/]] have the most immediate return.
**If you want the deepest single course:** [[compilers/index|compilers/]], then [[build-your-own-shit/04-your-own-language|build your own language]].

### The on-ramp

- [[programming-fundamentals/index|programming-fundamentals/]] — **[Beginner]** · 18 notes — what a program is → languages and translation → tooling → syntax → variables and types → control flow → collections → functions → recursion and the call stack → errors and debugging → planning → what to build next. Language-agnostic, assumes nothing
- [[software-engineering/index|software-engineering/]] — **[Beginner]** · 4 notes — what the *profession* is, as opposed to the craft. **Written because the rest of the vault assumed it and never said it**, and it is week 1 of [[learning/swe-101/index|SWE 101]]

### The core

- [[dsa/index|dsa/]] — **[Beginner → Advanced]** — **the largest course here.** Iterations and what they cost → data types → [[dsa/02-data-structures/index|data structures]] → algorithms → [[dsa/04-patterns/index|15 LeetCode patterns]] → a [[dsa/neetcode-150/index|NeetCode 150]] bank and an [[dsa/interview/index|interview]] folder
- [[how-computers-work/index|how-computers-work/]] — **[Beginner → Advanced]** · 34 modules — **electricity → semiconductors → logic gates → arithmetic → memory → a CPU you build yourself.** Every lab verified; ends in a working 16-bit machine with an assembler, an emulator and a language
- [[networking/index|networking/]] — **[Intermediate]** · 22 notes — the model and the link layer → IP and routing → UDP, TCP, congestion, sockets → DNS, HTTP, TLS, QUIC → middleboxes, performance, debugging
- [[os/index|os/]] — **[Intermediate → Advanced]** · 16 notes — the kernel/user split → processes and threads → scheduling → virtual memory → allocation → concurrency → filesystems → I/O models → syscalls and the ABI → isolation and containers → boot and init
- [[computer-architecture/index|computer-architecture/]] — **[Intermediate → Advanced]** · 15 notes — the ISA as a contract → data representation → assembly → the datapath → pipelining → branch prediction and Spectre → caches → out-of-order → memory models. **Where the vault's performance constants come from**

### The theory spine

Written to explain *why* the practical courses are shaped as they are.

- [[mathematics/index|mathematics/]] — **[Beginner → Advanced]** — foundations and number bases → [[mathematics/02-discrete-math/index|discrete maths]] → [[mathematics/03-geometry-trigonometry/index|geometry and trigonometry]] → [[mathematics/04-linear-algebra/index|linear algebra]] → [[mathematics/06-calculus/index|calculus]] (with first-order and higher-order differential equations since 2026-12-26) → [[mathematics/07-applied-and-computational/01-numerical-methods/index|numerical methods]]. **Merges a full secondary curriculum with a university one**, so each subject appears once
- [[theory-of-computation/index|theory-of-computation/]] — **[Advanced]** · 11 notes — the Chomsky hierarchy → automata → Turing machines → decidability and Rice's theorem → P vs NP → quantum. **Explains why [[compilers/index|compilers/]] is structured as it is**
- [[programming-language-theory/index|programming-language-theory/]] — **[Advanced]** · 10 notes — lambda calculus → semantics → type systems → inference → Curry–Howard → effects. **Where Rust's borrow checker comes from**
- [[information-theory/index|information-theory/]] — **[Intermediate]** · 10 notes — entropy → mutual information → compression → **cross-entropy and KL divergence** → channel capacity → error-correcting codes
- [[digital-signal-processing/index|digital-signal-processing/]] — **[Beginner → Advanced]** · 9 notes — signals & LTI → sampling & Nyquist → the frequency domain → the FFT → **convolution** (which is also a CNN's core) → filters → modulation & SDR

### Building and computing

- [[compilers/index|compilers/]] — **[Advanced]** · 12 notes — lexing → parsing → ASTs and scopes → type systems → IR → optimisation → codegen → **linking and loading** → bytecode VMs → GC → JIT. **Built to unblock [[build-your-own-shit/04-your-own-language|build-your-own-language]]**
- [[gpu-and-parallel-computing/index|gpu-and-parallel-computing/]] — **[Advanced]** · 10 notes — parallelism → GPU architecture and warps → CUDA → coalescing → the roofline model → multi-GPU. **The hardware under [[machine-learning/index|machine-learning/]]**
- [[computer-graphics/index|computer-graphics/]] — **[Intermediate → Advanced]** · 12 notes — the rendering equation → transforms → rasterisation → shading and PBR → the GPU pipeline → ray tracing → animation
- [[systems-engineering/index|systems-engineering/]] — **[Intermediate]** · 9 notes — emergence and the cost curve → requirements → the V-model → interfaces → trade studies → V&V → MBSE → FMEA. **The degree-shaped gap**
- [[old-unilag-systems-engineering/index|old-unilag-systems-engineering/]] — **[Course guide]** · all 99 courses (100 to 500 Level, plus two service courses) — the old UNILAG B.Sc. Systems Engineering curriculum, course by course; each topic in a course outline links to the lesson that teaches it, or says *not written yet*. **For students in the department**
- [[human-factors-and-ergonomics/index|human-factors-and-ergonomics/]] — **[Planned]** · 20 lessons, all Coming soon — fitting work, tools and products to people: method study and time standards → workstation and tool design → the work environment → health and safety → cognitive work design → shiftwork → global product design. **From the SSG 537 outline**
- [[image-processing/index|image-processing/]] — **[Planned]** · 13 lessons, all Coming soon — the psychophysics of vision → digitising → geometric and algebraic processing → spatial filtering → binary images → segmentation → shapes, representation and scene analysis. **From the SSG 542 outline**
- [[reliability-engineering/index|reliability-engineering/]] — **[Planned]** · 8 lessons, all Coming soon — deterministic reliability → the Arrhenius model → screening → life distributions → non-maintained and maintained systems → evaluation methods. **From the SSG 549 outline**
- [[finite-element-method/index|finite-element-method/]] — **[Beginner]** · all nine lessons; 3 mock exams on the SSG 533 page and 3 on the SSG 523 page — truss and beam elements → rigid elements → static and dynamic analysis → ODEs in a finite element formulation → heat transfer → NASTRAN. **From the SSG 533 and SSG 523 outlines**
- [[facility-planning/index|facility-planning/]] — **[In progress]** · 02–05 written, 01, 06 and 07 Coming soon — layout → material handling → analytical and computerised layout. **From the SSG 525 outline**
- [[manufacturing-systems-automation/index|manufacturing-systems-automation/]] — **[Planned]** · 8 lessons, all Coming soon — NC and DNC → materials handling → group technology → flexible manufacturing → process planning → CIM. **From the SSG 528 outline**
- [[statistical-quality-control/index|statistical-quality-control/]] — **[Planned]** · 9 lessons, all Coming soon — process quality → SPC → control charts → capability → acceptance sampling → process improvement → Six Sigma. **From the SSG 432 outline**
- [[production-planning-and-inventory-control/index|production-planning-and-inventory-control/]] — **[Intermediate]** · 21 lessons and a question bank — production systems and PPC → routing, dispatching and sequencing → forecasting and regression → aggregate, capacity and line balancing → inventory, costs, ABC and purchasing → MRP, JIT and DRP → warehouse control. **From the SSG 439 notes and papers**
- [[emerging-concepts-and-technologies/index|emerging-concepts-and-technologies/]] — **[Planned]** · 4 lessons, all Coming soon — the history of technology, lean manufacturing, space technology, nanotechnology. **From the SSG 437 outline**
- [[bio-inspired-computing/index|bio-inspired-computing/]] — **[Planned]** · 6 lessons, all Coming soon — embodiment, biological neural networks, computational and cognitive neuroscience models, bioinformatics; links out to genetic algorithms, swarms and SOMs where they already live. **From the SSG 438 outline**
- [[engineering-materials-and-the-environment/index|engineering-materials-and-the-environment/]] — **[Planned]** · 18 lessons, all Coming soon — the four material families and their properties → selecting materials → materials and the environment, ISO 14000, waste and recycling → new materials, EIA in Nigeria, flue gas. **From the SSG 326 (SSG 315) outline**
- [[rigid-body-dynamics/index|rigid-body-dynamics/]] — **[Planned]** · 15 lessons, all Coming soon — particle kinematics and kinetics, energy, momentum and impulse → moving axes → inertia and the inertia tensor → angular momentum → fixed-axis and plane motion → rolling, free motion, tops and gyrostats. **From the GEG 124 and SSG 320 outlines**
- [[engineers-in-society/index|engineers-in-society/]] — **[In progress]** · 18 lessons, 11 written — how science works, the engineering profession, nation building, logic, fallacies and philosophy; ethics is coming soon. **From the GEG 228 outline**
- [[statics/index|statics/]] — **[Planned]** · 10 lessons, all Coming soon — forces and Newton's laws → equilibrium, Lami's theorem and the polygon of forces → distributed forces, centroids and moments of inertia → trusses, beams and cables → friction. **From the GEG 113 outline**
- [[signals-and-systems/index|signals-and-systems/]] — **[Planned]** · 25 lessons, all Coming soon — signals and their operations → system properties → convolution → Fourier series and transform → Laplace, poles and stability → sampling and z → filters and random signals
- [[physics/index|physics/]] — **[Planned]** · 26 lessons, all Coming soon — units and graphs → heat and gases → fluids → oscillations → waves and sound → light → lab work
- [[chemistry/index|chemistry/]] — **[Planned]** · 27 lessons, all Coming soon — atoms and bonding → reactions, equilibrium, acids and redox → the elements → organic chemistry
- [[thermodynamics/index|thermodynamics/]] — **[Planned]** · 19 lessons, all Coming soon — systems and energy → the first law → pure substances and ideal gases → the second law and entropy → engine, power and fridge cycles
- [[fluid-mechanics/index|fluid-mechanics/]] — **[In progress]** · 17 lessons, 11, 14 and 16 written, the rest Coming soon — fluid properties → hydrostatics → flow and Bernoulli → pipes and flow measurement → dimensional analysis → pumps, turbines and hydropower
- [[circuit-theory/index|circuit-theory/]] — **[Planned]** · 16 lessons, all Coming soon — Ohm's and Kirchhoff's laws → network theorems → magnetic circuits → transients → AC in j-notation, power and resonance
- [[electrical-measurement-and-instrumentation/index|electrical-measurement-and-instrumentation/]] — **[Planned]** · 17 lessons, all Coming soon — errors → analogue and digital meters → potentiometers and bridges → oscilloscopes → transducers
- [[energy-engineering/index|energy-engineering/]] — **[Planned]** · 31 lessons, all Coming soon — energy sources and conversion → renewables, storage and the grid → modelling → efficiency, buildings and the environment → energy auditing
- [[power-systems-and-power-electronics/index|power-systems-and-power-electronics/]] — **[Planned]** · 18 lessons, all Coming soon — the grid, three-phase and load flow → faults → power devices, rectifiers, converters and inverters → grid codes, islanding and stability
- [[logistics-and-supply-chains/index|logistics-and-supply-chains/]] — **[Planned]** · 12 lessons, all Coming soon — industrial engineering → logistics and customer service → transport, warehousing and information → supply chains, finance and SCOR
- [[reinforcement-learning/index|reinforcement-learning/]] — **[Planned]** · 19 lessons, all Coming soon — bandits → MDPs and the Bellman equation → Monte Carlo and TD learning → function approximation, deep RL and policy gradients → multi-agent
- [[natural-language-processing/index|natural-language-processing/]] — **[In progress]** · 20 lessons, 02 to 12 written, the rest Coming soon — tokenising and cleaning text → tagging and names → n-gram models → parsing → meaning, sentiment and topics → translation, speech, question answering and generation
- [[mems/index|mems/]] — **[Planned]** · 14 lessons, all Coming soon — what MEMS are and scaling → deposition, lithography and etching → actuation → switches, resonators, RF, optical and biomedical MEMS
- [[biomechanics/index|biomechanics/]] — **[Planned]** · 11 lessons, all Coming soon — cells and tissues → tissue models → muscles, joints and the arm → biomaterials and fracture fixation
- [[entrepreneurship/index|entrepreneurship/]] — **[Planned]** · 19 lessons, all Coming soon — the entrepreneur → opportunities, ideas, plans and registration → finance, marketing, e-commerce and management → IP and Nigeria
- [[engineering-law/index|engineering-law/]] — **[Planned]** · 11 lessons, all Coming soon — common law and its sources → contracts → torts and criminal law → patents, companies and labour law
- [[drawing/index|drawing/]] — **[In progress]** · 27 lessons, 00 and 01 written, the rest Coming soon — flat and solid shapes → measuring and perspective → light and shading → copying a picture → landscape → people, movement and faces → one finished scene
- [[music/index|music/]] — **[In progress]** · 21 lessons, all written; reading music and theory come next — beat and rhythm → notes, scales, sol-fa and the staff → chords and bass → melody and song form → your own recorded song
- [[engineering-drawing-and-workshop-practice/index|engineering-drawing-and-workshop-practice/]] — **[Planned]** · 13 lessons, all Coming soon — sketching, isometric, sections, conics and developments → workshop safety, measuring tools, hand tools, welding and machines
- [[nigerian-studies/index|nigerian-studies/]] — **[Planned]** · 20 lessons, all Coming soon — Nigerian history and nation building → values and Nigeria today → peace, conflict, security and their resolution
- [[excel/index|excel/]] — **[Planned]** · 15 lessons, all Coming soon — set-up → formulas, functions, lookups, charts and pivots → what-if, Solver, statistics, economics and simulation
- [[nonlinear-dynamics-and-chaos/index|nonlinear-dynamics-and-chaos/]] — **[Planned]** · 15 lessons, all Coming soon — fixed points and bifurcations → the phase plane and limit cycles → Lorenz and strange attractors → maps, period doubling and fractals
- [[engineering-design-and-prototyping/index|engineering-design-and-prototyping/]] — **[Beginner → Intermediate]** · 36 notes — problem definition and stakeholder analysis → requirements engineering → TRIZ and SCAMPER → Pugh, Kano and decision matrices → refinement, the House of Quality and system architecture with MBSE → good design → CAD and FEA, drawings, DFMA, materials, factor of safety and mechatronics → prototyping and rapid fabrication → FMEA, reliability, safety and risk, verification and validation → manufacturing processes → professional practice and technical communication → a full worked study desk and design thinking. **From the SSG 532 notes, extended to the full course outline**
- [[engineering-economics/index|engineering-economics/]] — **[Beginner → Intermediate]** · 38 notes — cost concepts → time value of money and the six interest factors → nominal and effective rates, inflation and tax → present worth, annual worth, IRR and benefit-cost ratio → four depreciation methods and tax → cost estimation and the learning curve → risk, decision rules and sensitivity analysis → break-even for one and several products → demand, elasticity, production, supply and banking → capital budgeting and project management. **From the GEG 501 notes**
- [[systems-simulation/index|systems-simulation/]] — **[Beginner → Intermediate]** · 38 notes — systems, models and when to simulate → the simulation study → discrete-event simulation, queues, hand simulation, Little's law, M/M/1 and M/M/c → random numbers, the linear congruential method, KS, chi-square and autocorrelation tests, random variates and Monte Carlo → GPSS/H → model building and input analysis → verification, validation, calibration and output analysis → Arena. **From the SSG 418 and SSG 517 notes**
- [[planning-and-scheduling/index|planning-and-scheduling/]] — **[Beginner → Intermediate]** · 35 notes — projects, the triple constraint and PMBOK → the work breakdown structure, rolling wave planning and reserves → network diagrams, dummies, dependencies and precedence relationships → CPM forward and backward passes, float and arrow diagrams → PERT three-point estimates, probabilities, all-paths and cost PERT → crashing and the time-cost curve → resource loading, smoothing and levelling, priority rules (RAF, SAF, CAF) and Brooks' algorithm → scoring models, bar charts, line of balance, the master schedule and earned value. **From the SSG 513 notes**

---

## New to any of this?

- **Just want to not get hacked?** → [[cybersecurity/10-protecting-yourself/index|Protecting Yourself]] — eight notes, no code, no jargon. The six things that actually matter, and an ordered checklist for when it has already gone wrong.
- **Never used an LLM seriously?** → [[using-ai/index|Using AI]] — eight notes, no code, for people who want to _use_ these tools well rather than build with them.
- **Want the wire-level foundation?** → [[networking/index|Networking]] — the layer under devops, security and distributed systems.
- **Want to know what a computer actually is?** → [[how-computers-work/index|How Computers Work]] — starts at electricity and ends with a CPU you built.

---

## How the courses are written

Every course folder has an `index.md` entry point and notes numbered in reading order. Notes are tagged **[Beginner]** / **[Intermediate]** / **[Advanced]**, marking how much prior context a note assumes _within its folder_ — not absolute difficulty.

**Older notes** follow one shape: an everyday picture first — plain-language intuition before any depth · the actual content — tables, worked examples, real failure modes · key insight · related links out.

**Newer courses are held to [[COURSE-STANDARD|the course standard]]**, which asks for more: stated prerequisites, observable outcomes, a terminology table before any jargon, the mechanism built one step at a time, a **runnable lab whose expected output was generated from an actual run**, practice with answers hidden behind a fold, and a demonstrable finish line. `dsa/02-data-structures`, `dsa/04-patterns`, `how-computers-work`, `mathematics` and `compilers` are the ones converted so far.

Where a lab claims an output, that output came from executing the code — not from predicting it. Several labs exist specifically to check a claim the prose makes rather than to illustrate it: that omitting partial pivoting silently returns a wrong answer, that two triangles satisfy the same SSA data, that a hanging chain is not a parabola.

---

## What is actually built, and what is not

This vault labels its own gaps rather than implying uniform coverage.

**Built out and readable start to finish:** networking · DSA · backend · architecture · devops · java · AI/ML · using-ai · cybersecurity · hardware · research · concepts · operating systems · compilers · databases · how-computers-work · mathematics

**Written, but `[reference]` — read and assembled, not validated by building:** [[mobile/index|mobile]] (a full track plus Swift/Kotlin/Dart — nothing here has been shipped to a store by its author) · [[web3/index|web3]] (nothing in it has been deployed or audited by its author; [[build-your-own-shit/16-your-own-token-and-wallet|guide 16]] is the cheapest way to start closing that) · [[control-theory/index|control theory]] (3 mock exams each on the LAG-SSG 557 and LAG-SSG 555 pages) · [[continuum-mechanics/index|continuum mechanics]] · [[operations-research/index|operations research]] · [[robotics/index|robotics]] (with mobile manipulation, drones, swarms and robots that learn since 2026-12-26; 3 mock exams on the LAG-SSG 561 page) · [[databases/index|databases]] (the internals course) · much of the theory spine ([[theory-of-computation/index|theory of computation]] · [[computer-architecture/index|computer architecture]] · [[information-theory/index|information theory]] · [[gpu-and-parallel-computing/index|GPU & parallel]] · [[computer-graphics/index|graphics]] · [[programming-language-theory/index|PL theory]])

**Honest scaffold — a stated direction, not knowledge yet:** [[ai-automation/index|ai-automation]] · parts of [[frontend/index|frontend]] · the reserved folders in [[mathematics/index|mathematics]], which are listed by name so the shape of the curriculum stays visible

Where a folder is a plan rather than a course, it says so in its first paragraph. Where a topic has been read but not practised, the notes say that too — because _"reading is not a rank"_ is the rule the whole thing is organised around.

**The cheapest way to close a `[reference]` gap is a rep.** [[build-your-own-shit/index|build-your-own-shit/]] has the deep ones as full guides; the single best is [[build-your-own-shit/09-your-own-regex-engine|the regex engine]] — one evening, ~200 lines, and it turns the most abstract folder in the vault into running code.

**Four of the theory-spine folders got their first build guide in Sep 2026** — [[build-your-own-shit/21-your-own-compressor|a compressor]] for information theory, [[build-your-own-shit/22-your-own-ray-tracer|a ray tracer]] for graphics, [[build-your-own-shit/19-your-own-tcp-ip-stack|a TCP/IP stack]] for networking and [[build-your-own-shit/20-your-own-raft-kv-store|a Raft key-value store]] for distributed systems. **The compressor is the cheapest of the four**: a weekend, and `gunzip` decompresses your output.

---

## Related

- [[project-ideas|Project Ideas]] — the reps, graded 🟢🟡🔴 with a *done when* for each
- [[build-your-own-shit/index|build-your-own-shit/]] — the deep systems reps, as guides: what to cover, in any language
- [[practicals/index|practicals/]] — the same builds done step by step, one subject per project and language
- [[PRIMETECHIE|The Primetechie Path]] — where all of this sits as rank gates
- [[INTERVIEW|Interview Prep]] — `dsa/`, `os/` and `networking/` all have banks
- [[BUILD-PLAN|Build Plan]] — what is being worked on next
- [[BUILD-PLAN-DONE|Build Plan: Done]] — what is finished
- [[COURSE-STANDARD|Course Standard]] — the shape a lesson is held to

---

_Knowledge base of **Kingsley Ihemelandu** — Systems Engineer · Builder · Founder [@Spectroniq](https://linkedin.com/company/spectroniq). Started properly during SIWES 2026, IT Consortium, Accra. Source on [GitHub](https://github.com/kingsleydaprime/knowledgebase)._
