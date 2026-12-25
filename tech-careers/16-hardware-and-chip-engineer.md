---
id: 50f08dc3-cf01-4499-9fa3-751682d34875
---

# Hardware and Chip Engineer

**A hardware engineer designs the physical parts of computers: the chips, the circuit boards, and the systems they go into. A chip engineer (or semiconductor engineer) designs the chips themselves: the processors, graphics chips and memory that every phone, laptop and AI data centre runs on.**

## Before you start
<!-- bite: 18a08ef6-b6ab-4aae-a9aa-bbeb99ecb3ca -->

You've read [[tech-careers/01-how-to-choose-a-tech-career|How to Choose a Tech Career]].

After this lesson you will be able to:

- describe what hardware and chip engineers do, and their normal day;
- say what the numbers show about pay and the shortage of chip engineers;
- explain why AI is raising demand for chips and the people who design them;
- list the skills and study the job needs, with the vault's subjects for each;
- say what this career looks like from Nigeria.

## What a hardware and chip engineer is
<!-- bite: 1f6c285a-77d6-402c-a9c8-8e1646503638 -->

Every program in this subject runs on a chip somebody designed. Why do those people often earn more than software engineers?

## The areas of chip work
<!-- bite: 6b5e030a-a16b-4d38-8033-23cffa2cfb3f -->

1. **Chip design**: describing what the chip does, in a hardware language like Verilog, then checking it works.
2. **Verification**: proving the design has no bugs before it's built. Often the biggest team.
3. **Physical design**: placing billions of transistors and wires so the chip is fast and doesn't overheat.
4. **Board and system design**: putting chips on circuit boards and into products.
5. **Manufacturing (fabs)**: the factories that make chips, with their own engineers and technicians.

## Think of it like this
<!-- bite: c8079aff-70a3-41b9-a791-d9c7a5519e91 -->

Think of building a city before anyone can live in it. A chip designer plans every road, junction and traffic light for billions of cars (the electrical signals), all moving at once, and they must never crash. And once the city is built, you can't dig up a road: if there's a mistake, you build a new city.

That's why chip engineers check everything so carefully. A software bug is fixed with an update. A chip bug can cost millions of dollars and months of delay.

Where the picture stops working: a city is built over years. A chip factory prints thousands of copies of your city on silicon wafers every week.

## Terms used in this lesson
<!-- bite: d832e908-d694-4e9b-9bd8-70801fa42d0d -->

1. **Semiconductor**: A semiconductor is a material, usually silicon, whose ability to carry electricity can be controlled, which is what makes transistors possible.
2. **Transistor**: A transistor is a tiny electrical switch; a modern chip has billions of them.
3. **Verilog**: Verilog is a hardware description language: you write code that describes a circuit, not a program.
4. **Fab**: A fab (fabrication plant) is a factory that makes chips.
5. **GPU**: A GPU is a chip built to do thousands of calculations at once, which is what training and running AI needs.

## 1. A normal day
<!-- bite: a669ebde-2720-480f-bc85-9a1999c14dff -->

![One normal day for a chip design engineer: stand-up, writing hardware description code for a block of the chip, running simulations, reviewing timing results, a design review](images/tc-hw-day.svg)

1. **9:00, stand-up.**
2. **9:30, describe a block** of the chip in Verilog: say, the part that moves data between memory and the processor.
3. **13:00, simulate** it: feed it millions of test inputs and check every output.
4. **14:30, check timing and power**: do the signals arrive in time at 3 GHz? Will it get too hot?
5. **16:00, design review** with the team before the block is handed on.

## 1. A normal day: what it tells you
<!-- bite: a7029c00-4d54-4024-a9e7-bed89c2b715e -->

Chip work is **slow, careful and expensive to get wrong**. AI tools are starting to help with layout and verification, but the stakes mean every result is checked by people. Patience and precision matter as much as cleverness.

## 2. Where it's heading: well paid
<!-- bite: d37866ea-c3e5-4324-b8f8-a8a3803d3f1b -->

![US Bureau of Labor Statistics median pay in May 2025: computer hardware engineers 161,740 dollars a year, software developers 134,040 dollars](images/tc-hw-pay.svg)

The US Bureau of Labor Statistics found **computer hardware engineers** earned a median **$161,740** a year in May 2025, about **$27,700 more** than software developers ($134,040). It projects the job to grow **9%** from 2025 to 2035.

But it's a small job: about **76,100** hardware engineers in the US, against about 1.7 million software developers. High pay, few seats, and most of them need a strong degree.

## 2. Where it's heading: a shortage
<!-- bite: 9bd0afd5-d3d9-4b39-8451-3d7e88909d46 -->

![Semiconductor Industry Association and Oxford Economics, 2023: about 67,000 US chip industry jobs could go unfilled by 2030: 27,300 engineers, 26,400 technicians and 13,400 computer scientists](images/tc-chip-gap.svg)

The US chip industry body (SIA) and Oxford Economics estimated in 2023 that about **67,000** US chip jobs could go **unfilled by 2030**: **27,300 engineers**, **26,400 technicians** and **13,400 computer scientists**. That's because the US is building new chip factories, under the 2022 CHIPS Act, faster than universities are producing people.

**Why AI matters here**: AI runs on chips, especially GPUs, and the demand for them has exploded. Every new AI data centre needs chips designed, verified and built. Software can't be written for AI faster than the chips to run it can be made.

## 3. What you need to know
<!-- bite: 524258d3-7226-46a7-808f-915b9a25a701 -->

![The route to chip engineering: electricity and digital logic, how computers work, computer architecture, GPUs, digital design and Verilog (not in the vault yet), and usually an electrical or computer engineering degree](images/tc-hw-route.svg)

Learn them in the order the picture shows; the next part lists each one with its subject.

## 3. What you need to know, in order
<!-- bite: 9a46f641-b5a0-4f6a-9120-6bbd64059350 -->

1. [[hardware/01-electricity|Electricity]] and [[hardware/02-digital-and-analog|digital and analogue]].
2. [[how-computers-work/index|How Computers Work]]: [[how-computers-work/02-semiconductors/01-atoms-and-electrons|semiconductors]], transistors and [[how-computers-work/04-logic/01-gates-from-transistors|logic gates built from transistors]].
3. [[computer-architecture/index|Computer Architecture]]: [[computer-architecture/06-the-datapath|the datapath]], [[computer-architecture/07-pipelining|pipelining]], [[computer-architecture/09-the-memory-hierarchy|the memory hierarchy]] and [[computer-architecture/10-caches-in-depth|caches]].
4. [[gpu-and-parallel-computing/index|GPU and Parallel Computing]]: the chips AI runs on.
5. Digital design with Verilog or VHDL, verification, and physical design. **Not in the vault yet.**
6. Board design: [[hardware/10-kicad-basics|KiCad basics]].

## 4. How people get in
<!-- bite: f155125d-ab49-4478-80cb-ac7c842572ec -->

**This is the one job in the subject where a degree really matters.** Most chip engineers have a degree in **electrical, electronic or computer engineering**, and many have a **master's**. The maths and physics run deep, and employers filter on it.

The usual routes:

1. **Electrical or computer engineering degree**, then a graduate job or internship at a chip company.
2. **A master's** in VLSI (chip design) or computer architecture, often abroad.
3. **Verification engineer** first: it's the biggest team and leans more on software skills, so software engineers sometimes cross over this way.

## 4. How people get in: the proof
<!-- bite: 7af406d6-a761-48d2-9531-4bb9057fd7d4 -->

1. **A design on an FPGA** (a chip you can reprogram): a small processor or a video controller, described in Verilog, tested in simulation, running on a cheap FPGA board.
2. **A board you designed** in KiCad, manufactured cheaply online, that works.
3. **A write-up** of a bug you found in simulation and how you traced it.

The vault's [[hardware/projects|Hardware projects]] and [[hardware/interview/index|Hardware interview prep]] cover the electronics side.

## 5. The Nigerian angle
<!-- bite: d9233329-3c35-402d-84ab-6231819d9639 -->

**Honestly: almost no chip design jobs in Nigeria yet.** There are no chip factories here, and chip design teams are mostly in the US, Taiwan, South Korea, Europe, India and Israel.

**What that means for you:**

1. **Study abroad is the usual route.** Many Nigerian electrical engineering graduates do a master's abroad and join chip companies there.
2. **Board and systems hardware is closer to home**: designing electronics for solar systems, meters, telecoms equipment and devices is real work here ([[tech-careers/17-embedded-and-mechatronics-engineer|lesson 17]]).
3. **Verification can be remote** at some companies, and it uses software skills you can learn anywhere.

We haven't found a reliable source for Nigerian hardware engineering salaries, so this lesson doesn't quote one.

## Common pitfalls
<!-- bite: 519e1f80-2de2-46cd-8867-35787e28d996 -->

1. **Skipping the physics and maths.** Chip design rests on electronics, digital logic and computer architecture. There's no shortcut.
2. **Thinking it's software.** Verilog looks like code, but it describes circuits that all run at once. Think in hardware.
3. **No hands-on work.** An FPGA board is cheap. Build something that runs, not just simulations.
4. **Ignoring the degree question.** If this is your goal, plan your degree (or master's) around it early.

## Check your understanding
<!-- bite: 1764a5e4-0098-4082-aedb-c9550f53e801 -->

1. <!-- q: mcq id="a0eeb22e" -->
   Which team proves a chip design has no bugs before it's manufactured?

   - [ ] physical design
   - [x] verification
   - [ ] the fab
   - [ ] board design

   <details><summary>Answer</summary>

   Verification: running huge numbers of simulated tests to prove the design behaves correctly. It's often the biggest team.

   </details>

2. <!-- q: exact id="02947fba" answer="27700" accept="27,700,$27,700,27700 dollars" -->
   The US Bureau of Labor Statistics found median pay in May 2025 of $161,740 a year for computer hardware engineers and $134,040 for software developers. How many dollars more did hardware engineers earn at the median?

   <details><summary>Answer</summary>

   $161,740 − $134,040 = $27,700.

   </details>

## Check your understanding: more questions
<!-- bite: 73cdfcd9-7d88-4938-9237-77d6bfbda7cc -->

1. <!-- q: open id="2a44876e" -->
   Why is a bug in a chip much more costly than a bug in software?

   <details><summary>Answer</summary>

   Software can be fixed with an update. A chip, once manufactured, can't be changed: fixing a bug means redesigning and manufacturing again, which can cost millions of dollars and months.

   </details>

2. <!-- q: open id="fd7bc896" -->
   SIA and Oxford Economics estimated about 67,000 US chip jobs could go unfilled by 2030: 27,300 engineers, 26,400 technicians and 13,400 computer scientists. Give one reason for the shortage.

   <details><summary>Answer</summary>

   New chip factories are being built (under the CHIPS Act) faster than universities produce engineers and technicians; and AI is driving demand for chips.

   </details>

3. <!-- q: open id="c4263d33" -->
   There are almost no chip design jobs in Nigeria. Name two ways a Nigerian engineer can still move towards this career.

   <details><summary>Answer</summary>

   Any two: a master's abroad in chip design or computer architecture; board and systems hardware work at home (solar, meters, telecoms); verification roles, some remote, that use software skills; FPGA projects to build a portfolio.

   </details>

## Before moving on
<!-- bite: 8dd836cd-e26e-4c7e-8bc1-8c3dd9b81abe -->

You can describe the areas of chip work and a chip engineer's day, explain the pay and the shortage, explain why AI drives demand, list the route through the vault, and say what the career looks like from Nigeria.

**Next:** [[tech-careers/17-embedded-and-mechatronics-engineer|Embedded and Mechatronics Engineer]]: the software that lives inside machines.

## About this lesson
<!-- bite: 8a74c058-2a4f-4188-967f-60e615de6e67 -->

- **Level:** beginner. Part of [[tech-careers/index|Tech Careers]].
- **Sources:** US Bureau of Labor Statistics, [*Occupational Outlook Handbook*: Computer Hardware Engineers](https://www.bls.gov/ooh/architecture-and-engineering/computer-hardware-engineers.htm), 2025–35 edition (9% growth; 76,100 jobs in 2025; median $161,740 in May 2025 against $134,040 for software developers, from the same page's comparison table). Semiconductor Industry Association and Oxford Economics, [*Chipping Away*](https://www.semiconductors.org/america-faces-significant-shortage-of-tech-workers-in-semiconductor-industry-and-throughout-u-s-economy/), July 2023 (about 67,000 jobs at risk of going unfilled by 2030: 27,300 engineers, 26,400 technicians, 13,400 computer scientists). Checked 2026-12-09.
- **Not checked:** Nigerian salary figures; none quoted. The SIA figure is a 2023 projection, not a count.
- **Pictures:** made by `scripts/diagrams/careers.py`; the normal day is an illustration, not survey data.
- **Written:** 2026-12-09. Reported, not lived.
