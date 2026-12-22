---
id: 643834d1-0ce1-4b4c-961c-3aedb666813a
---

# Lab Reports

A lab report is the write-up of one practical: what you set out to find, how you measured it, what you got, and what the results mean, written so the reader could repeat it.

## Before you start
<!-- bite: 926544cb-21a8-41af-91ef-0e6d8c9fc873 -->

Read [[research/22-what-reports-are|What Reports Are]] first, and have `reports/report-template.docx` and `formats.md` with your department's lab-report rules. Uncertainty and significant figures come from [[research/09-analyzing-and-interpreting-results-2|Analysing and Interpreting Results 2]]. For the practical you need your rain-gauge tin, a ruler marked in millimetres, and a measuring jug or a 100 mL syringe.

After this lesson you will be able to:

1. lay out a lab report in its standard sections, and say what each must contain;
2. write a procedure someone else could repeat;
3. present results with units, uncertainties and worked calculations;
4. write a discussion that compares results with theory and explains the gap;
5. check your report against a typical marking scheme before you hand it in.

## What a lab report is
<!-- bite: 3a121e3d-3b31-4a59-ba2e-7226429352c2 -->

In most engineering and science courses, you write a lab report after almost every practical. The practical usually isn't new research: you're measuring something whose answer is known, such as a spring's stiffness or a resistor's value. The report shows the lecturer that you can **measure carefully, calculate correctly, and explain honestly** why your number differs from the textbook's.

That last part is where most marks are won or lost. Every real measurement differs from theory a little. A good lab report says by how much, compares that with the uncertainty in the measurement, and gives the likely causes. A weak one says "the experiment was successful" and stops.

## Where we stopped
<!-- bite: a878fa96-c63c-4bf4-b52b-8956668b3eac -->

`reports/` has the template, the formats and a portfolio plan. The first report on the plan is a lab report. Its practical is short, and it checks something the weather study relied on without testing: **does your rain gauge read correctly?** You'll pour known volumes of water into the tin, measure the depth, compare with theory, and write it up.

## Think of it like this
<!-- bite: ef0d77ca-82d8-49d5-b0d0-96fed23e6fe1 -->

Think of a recipe you've tested. You don't just say "I made jollof rice and it was nice." You write the ingredients and amounts, the steps in order, what came out, and what you'd change: "it was slightly dry; next time add 50 mL more stock." Anyone could follow it and get the same pot.

A lab report is a tested recipe for a measurement, plus an honest note on how the result compared with what the recipe promised.

**Where the analogy stops working.** A cook adjusts by taste. A lab report must give numbers: how far off, how sure, and why. "Slightly off" earns nothing.

## The sections of a lab report
<!-- bite: 76cc9606-5669-4022-b455-f4baae063176 -->

Departments vary in names, but nearly every lab report has these, in order:

1. **Title** (with your name, the date and the course).
2. **Aim** (or objective): one or two sentences on what you set out to measure or verify.
3. **Theory**: the principle and the equation you'll compare with, with every symbol defined.
4. **Apparatus**: the equipment, with each instrument's resolution.
5. **Procedure**: what you did, in order, in the past tense.
6. **Results**: the readings in a table, with units, and a graph.
7. **Calculations**: worked once in full, then summarised.
8. **Discussion**: the result against theory, the uncertainty, the sources of error, and improvements.
9. **Conclusion**: the answer to the aim, with the number.
10. **References**, and **precautions** if your department asks for them.

## Aim and theory
<!-- bite: 947fa75c-1eb1-4d25-bc50-6083eb295ee6 -->

**The aim** is short and checkable: "To check that a straight-sided tin rain gauge reads water depth correctly, by comparing measured depths with depths calculated from known volumes."

**The theory** gives the equation, in words first: water poured into a straight-sided tin spreads over the base, so its depth is the volume divided by the base area.

$$h = \frac{V}{A}, \qquad A = \pi \left(\frac{d}{2}\right)^2$$

where $h$ is the depth, $V$ the volume, $A$ the area of the base and $d$ the tin's inside diameter. With $V$ in mL (which is cm³) and $A$ in cm², $h$ comes out in cm, so multiply by 10 for mm.

This is also why the tin works as a rain gauge: rain of depth 1 mm over any area fills a straight-sided tin to 1 mm, whatever its width.

## Seeing the theory
<!-- bite: 6d319a79-d837-4ea3-acf4-fdea1be90cf0 -->

![Seeing the gauge theory: a straight-sided tin 10.0 cm across has a base area of 78.54 square centimetres, so 100 mL of water (100 cubic centimetres) stands 12.73 mm deep in it: depth equals volume divided by base area. The water depth in the drawing is exaggerated; with every symbol defined, the same equation gives the theory depth for every volume poured](images/rs-gauge-theory.svg)

See the tin from the side: the diameter across the top gives the base area, the volume you pour in spreads over that base, and the depth it reaches is the volume divided by the area. That is the whole theory above, drawn: measure the diameter once, and every theory depth follows.

## Apparatus and procedure
<!-- bite: c7ce1396-f6e7-4910-81fc-7f257a284b05 -->

**Apparatus** lists each item with its **resolution**, the smallest step it can show:

1. Straight-sided tin, inside diameter $10.0 \pm 0.1$ cm (measured with the ruler across the top, at two angles).
2. Ruler, marked in mm: readings $\pm 0.5$ mm.
3. Measuring jug, marked every 50 mL: volumes $\pm 5$ mL.

**The procedure** is in the past tense, in order, with enough detail to repeat, and without the "I then took the…" story:

1. The tin was placed on a level table.
2. 100 mL of water was poured in from the jug.
3. The depth was read with the ruler held upright against the inside wall, at eye level with the bottom of the water's curved surface (the meniscus).
4. Steps 2 and 3 were repeated, adding 100 mL each time, up to 500 mL.

(Some departments now accept the active voice, "we placed…": check `formats.md`.)

## Results and the worked calculation
<!-- bite: 66ad6571-56ad-430b-a8af-53b16e41a29d -->

Present the readings in a table with units in the header, and the theory beside them:

| Volume $V$ (mL) | Measured depth (mm) | Theory depth (mm) | Measured / theory |
|---|---|---|---|
| 100 | 12.5 | 12.73 | 0.982 |
| 200 | 25.0 | 25.46 | 0.982 |
| 300 | 37.5 | 38.20 | 0.982 |
| 400 | 50.0 | 50.93 | 0.982 |
| 500 | 62.5 | 63.66 | 0.982 |

**One calculation in full**, for 100 mL: $A = \pi \times 5.0^2 = 78.54$ cm², so $h = 100 / 78.54 = 1.273$ cm $= 12.73$ mm. The measured depth was 12.5 mm, so measured / theory $= 12.5 / 12.73 = 0.982$: about **1.8% low**.

## The graph
<!-- bite: 7e90dde0-d5ae-44fe-bc7c-313f207f381e -->

A graph shows the whole result at once:

![Calibrating the tin rain gauge: water depth against volume poured. The straight line is the theory for a tin 10.0 cm across, whose base is 78.54 square centimetres: 100 mL should stand 12.73 mm deep, 500 mL 63.66 mm. The five measured depths, 12.5, 25.0, 37.5, 50.0 and 62.5 mm, sit just below the line, all about 1.8 percent low. Error bars of plus or minus 0.5 mm show the ruler's reading uncertainty, which is 4 percent of the smallest reading but under 1 percent of the largest](images/rs-gauge-calibration.svg)

Every point sits just under the theory line, by the same fraction. Plot measured points as **markers** with error bars, and the theory as a **line**: the reader sees at once whether theory and measurement agree. Label both axes with units, and give the graph a number and a caption ([[research/13-figures-tables-and-presenting-data-1|lesson 13]]).

## Uncertainty: is 1.8% a real difference?
<!-- bite: fe1e20f5-ef9e-44cb-b1e2-39a939723537 -->

Before explaining the 1.8%, check whether it's bigger than the measurements' own uncertainty:

1. **Ruler, ±0.5 mm:** that's $0.5 / 12.5 = 4\%$ of the smallest reading, but only $0.5 / 62.5 = 0.8\%$ of the largest. That's why you measure up to the biggest volume: the same ruler error matters less.
2. **Jug, ±5 mL:** 5% at 100 mL, 1% at 500 mL.
3. **Diameter, ±0.1 cm on 10.0 cm:** the area depends on $d^2$, so a 1% uncertainty in $d$ is about a **2%** uncertainty in the area, and in every theory depth.

So the 1.8% gap is **inside** the area's 2% uncertainty alone. If the tin were 10.09 cm across instead of 10.0, theory and measurement would match exactly, and 10.09 is within the $\pm 0.1$ cm you measured.

## Writing the discussion
<!-- bite: 275c4af4-4bdb-464c-8eb4-5bc2ac0cf6b7 -->

The discussion is where the marks are. Answer four questions, in this order:

1. **How did the result compare with theory?** "Every measured depth was 1.8% below theory, the same fraction at every volume."
2. **Is the difference bigger than the uncertainty?** "No: a ±0.1 cm uncertainty in the diameter gives ±2% in the area. A diameter of 10.09 cm, within that range, explains the gap exactly."
3. **What are the likely causes, and which way does each push?** "A slightly wider tin than measured, or reading just below the meniscus, would both make the depth read low. Because the ratio is the same at every volume, the cause is a fixed proportion, which fits the diameter and not a fixed reading offset."
4. **What would improve it?** "Measure the diameter with vernier callipers (±0.01 cm), and pour volumes with a syringe."

Then say what it means for the study: "The gauge reads within its uncertainty, so no correction is needed for the weather study's rain readings."

## The conclusion
<!-- bite: ca96a1a6-0760-452d-bfbe-b371e702ebcb -->

One short paragraph that answers the aim with numbers:

> The tin gauge's measured depths were 1.8% below those calculated from the volumes poured, which is within the 2% uncertainty from measuring the tin's diameter. The gauge reads correctly within its uncertainty, and the weather study's readings need no correction.

No new information, no "the experiment was successful", no "the aim was achieved" without the number.

## How lab reports are marked
<!-- bite: 3b67481f-313b-4da9-91ed-a76fa7e6824e -->

A typical marking scheme looks like this (yours will differ; ask for it):

| Section | Marks |
|---|---|
| Aim and theory | 15 |
| Apparatus and procedure | 15 |
| Results, table and graph | 25 |
| Calculations | 10 |
| Discussion (comparison, uncertainty, errors, improvements) | 25 |
| Conclusion, references and presentation | 10 |

Notice that the discussion carries as much as the results. Results show you measured; the discussion shows you understood.

## Step 1: run the practical
<!-- bite: 195bda81-0898-441f-a8ed-6dd90703dc18 -->

Do the practical in the procedure above with your own tin, jug and ruler. Before you start, measure the tin's inside diameter at two angles and write both readings down.

Record everything in `reports/lab-notebook.md` **as you go**, in ink style: date, equipment, each reading with its unit, anything odd ("water splashed on the 300 mL pour"). Don't tidy or "fix" readings afterwards: [[research/10-research-ethics-and-integrity|lesson 10]]'s rule about raw data applies in the lab too.

**Done when** `lab-notebook.md` holds the date, the two diameter readings, and five depth readings with units.

## Step 2: calculate and plot
<!-- bite: 18e1ce1a-1b03-4430-af89-bb38847e16a7 -->

Work out the area and the five theory depths, by hand for the first and then in a spreadsheet or a few lines of Python for the rest. Add the measured / theory column. Plot measured depth (markers, with ±0.5 mm error bars) and theory (a line) against volume.

Then do the uncertainty check: the ruler's percentage at your smallest and largest reading, and the area's percentage from your diameter uncertainty.

**Done when** your table has all four columns, your graph has labelled axes with units, and you know whether your gap is inside or outside the uncertainty.

## Step 3: write the report
<!-- bite: bc595eb5-5037-4dc9-be64-f606d6801731 -->

Copy `report-template.docx` to `reports/lab-gauge-calibration.docx` and write the report, section by section, in your department's lab-report format from `formats.md`. A lab report is short: usually 4–8 pages, often without a table of contents.

Write the discussion by answering the [four questions](#writing-the-discussion) with your own numbers. If your gap is *outside* the uncertainty, that's not failure: find the cause, and say so.

**Done when** every section in your department's format is there, the calculation is worked once in full, and the discussion answers all four questions with numbers.

## Step 4: mark it yourself
<!-- bite: f3273895-bdcd-427f-9b19-13eaa3a311cf -->

Mark your report against your department's scheme (or the [typical one](#how-lab-reports-are-marked)), section by section, honestly. Then check:

1. Every number has a unit and a sensible number of significant figures.
2. The table and graph have numbers and captions.
3. The conclusion answers the aim with a number.
4. Nothing in the procedure says "I then…".

Fix what you find, and export `lab-gauge-calibration.pdf`.

**Done when** your self-mark is written at the top of `lab-notebook.md`, with one line on what you fixed.

## Your project so far
<!-- bite: 42f17834-31de-49f4-b60b-688681bf1122 -->

```text
my-study/
├── ...
└── reports/
    ├── formats/
    ├── formats.md
    ├── report-template.docx
    ├── plan.md
    ├── lab-notebook.md            ← NEW: raw readings as taken, and your self-mark
    ├── lab-gauge-calibration.docx ← NEW: the lab report
    └── lab-gauge-calibration.pdf  ← NEW
```

**Done when** the practical is recorded, the report is written in your department's format, and it's self-marked and fixed.

## Terms used in this lesson
<!-- bite: a4b0f14e-e271-4597-b73a-fd456165c5c1 -->

1. An **aim** is the one- or two-sentence statement of what a practical sets out to measure or verify.
2. **Resolution** is the smallest step an instrument can show, such as 1 mm on a ruler.
3. **Uncertainty** is how far a measured value could reasonably be from the true value, written as ± an amount or a percentage.
4. A **meniscus** is the curved surface of a liquid in a container; read the bottom of it for water.
5. A **systematic error** pushes every reading the same way, such as a wrongly measured diameter; a **random error** scatters readings both ways, such as reading the ruler slightly differently each time.
6. **Percentage difference** is how far a measured value is from theory, as a percentage of the theory value.

## Common pitfalls and traps
<!-- bite: 4aa20698-06de-4aba-897c-a11ac4a2468e -->

1. **"The experiment was successful"** instead of a number compared with theory.
2. **No uncertainty**, so the reader can't tell if the gap matters.
3. **Blaming "human error"** without saying which reading, or which way it pushes.
4. **A procedure written as a story** ("then I went and got the jug…").
5. **Tidying readings afterwards** so they fit the theory.
6. **Units missing** from table headings and graph axes.

## Check your understanding
<!-- bite: 61afb794-3758-4b45-98dc-e96cc66ec9dd -->

Try each one before you open the answer.

1. <!-- q: mcq id="3c7a9e51" -->
   Which sentence belongs in a lab report's procedure?

   - [ ] "First I went to the lab and got the equipment ready."
   - [x] "The pendulum was released from 10° and the time for 20 swings was measured with a stopwatch."
   - [ ] "The experiment went well."
   - [ ] "The period of a pendulum depends on its length."

   <details><summary>Answer</summary>

   It says exactly what was done, with the numbers needed to repeat it, in the past tense. The fourth is theory; the others are story or opinion.

   </details>

2. <!-- q: exact id="b0e5f8d2" answer="4" -->
   A tin's diameter is measured as $8.0 \pm 0.16$ cm. About what percentage uncertainty does that give in the tin's base area? (Give a whole number.)

   <details><summary>Answer</summary>

   $0.16 / 8.0 = 2\%$ in the diameter. Area depends on $d^2$, so the percentage doubles: about **4%**.

   </details>

3. <!-- q: mcq id="7f1c2a90" -->
   A spring's measured stiffness is 2.5% below the textbook value, and the measurement's uncertainty is ±4%. What should the discussion say?

   - [ ] The spring is faulty
   - [ ] The experiment failed
   - [x] The result agrees with the textbook within its uncertainty
   - [ ] The textbook is wrong

   <details><summary>Answer</summary>

   A 2.5% gap inside a ±4% uncertainty means the measurement can't tell the two apart: they agree within uncertainty. Then say how to shrink the uncertainty.

   </details>

4. <!-- q: mcq id="4e8b6d13" -->
   Every measured depth in a gauge calibration is 3 mm too high, at every volume. What kind of cause does that suggest?

   - [ ] A proportional error, like a wrong diameter
   - [x] A fixed offset, like the ruler's zero not starting at the tin's base
   - [ ] Random error
   - [ ] No error

   <details><summary>Answer</summary>

   The same number of millimetres at every volume is a fixed offset. A proportional cause (a wrong diameter) would give the same *percentage* at every volume instead, as in this lesson.

   </details>

5. <!-- q: exact id="d95a3c6f" answer="15.92" -->
   A straight-sided tin has inside diameter 8.0 cm. To two decimal places, how deep (in mm) should 80 mL of water stand in it?

   <details><summary>Answer</summary>

   $A = \pi \times 4.0^2 = 50.27$ cm². $h = 80 / 50.27 = 1.592$ cm $= 15.92$ mm.

   </details>

6. <!-- q: open id="a2c6e07b" -->
   Rewrite this conclusion so it would earn marks: "The experiment was successful and the aim was achieved. The results were close to theory."

   <details><summary>Answer</summary>

   For example: "The measured depths were 1.8% below theory at every volume, within the 2% uncertainty from the tin's diameter, so the gauge reads correctly within its uncertainty." It answers the aim with a number, compares with uncertainty, and says what it means.

   </details>

## Before moving on
<!-- bite: ef55bbb0-71f1-4c7d-80cd-946444517950 -->

You're done when you can lay out a lab report's sections, write a repeatable procedure, present results with units, a worked calculation and a graph, check a gap against the uncertainty, and write a discussion and conclusion with numbers. Your gauge calibration report is written, self-marked and fixed.

Recap: aim, theory, apparatus, procedure, results, calculations, discussion, conclusion. Record raw readings as you take them. Work one calculation in full. In the discussion, compare with theory, check the gap against the uncertainty, name causes and the way each pushes, and suggest improvements. Conclude with the number.

**Next:** [[research/24-technical-reports|Technical Reports]]. A lab report is for a lecturer who knows the answer. Next, a report for someone who doesn't, and has to decide something: the weather study rewritten as a recommendation.

## Related
<!-- bite: 8d64198a-a7db-4138-9862-1d4278dd628b -->

- [[research/09-analyzing-and-interpreting-results-2|Analysing and Interpreting Results 2]]: uncertainty and honest comparison.
- [[research/13-figures-tables-and-presenting-data-1|Figures, Tables and Presenting Data 1]]: graphs and tables with captions.
- [[research/06-methodology-and-experiment-design-1|Methodology and Experiment Design 1]]: the gauge this practical checks.
- [[mechatronics/08-measurement-uncertainty|Measurement Uncertainty]]: combining uncertainties in more depth.

## About this lesson
<!-- bite: 8314ba65-f092-4dcb-a742-d0447237e98a -->

**Level:** beginner. Lesson 23 of the research subject, part D (reports). It covers the sections of a lab report, aim and theory, apparatus with resolution, a repeatable procedure, results with a worked calculation and a graph, checking a gap against the uncertainty, the discussion's four questions, the conclusion, and a typical marking scheme. It moves part D forward: the rain-gauge calibration practical, recorded in `lab-notebook.md` and written up as `lab-gauge-calibration`.

**Sources:** standard undergraduate lab-report practice in engineering and physics; for combining uncertainties in more depth, see [[mechatronics/08-measurement-uncertainty|Measurement Uncertainty]]. The example readings are made up to show a typical result; yours will differ. Written to the course standard on 2026-12-08; every number in the example (area, theory depths, the 1.8% gap, the 2% area uncertainty, the implied 10.09 cm diameter, and the quiz's 15.92 mm and 4%) is asserted by `scripts/diagrams/research.py`, which also draws the graph.
