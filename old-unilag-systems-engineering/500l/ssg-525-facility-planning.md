---
id: 4e8bb1d8-96c8-47e4-8bb5-0582a1b12ecc
kind: guide
---

# SSG 525: Facility Planning

**This page is the contents of SSG 525: every topic in the course outline, the lessons that teach it, and every part of each lesson you read.**

- **Level:** 500 Level, second semester
- **Units:** 2
- **Status:** Elective (Industrial and Management Engineering)

## Topics

Read the topics in order. Under each topic is every part you read, in the order the lessons teach it, and each one links straight to it. Where a line says *worked examples*, start at the first one and work through them all.

1. **[[operations-research/07-integer-programming|Facility location]]**
   - [[operations-research/07-integer-programming#2. Why not just round?|Why not just round?]]
   - [[operations-research/07-integer-programming#3. Modelling with binary variables|Binary variables]]
   - [[operations-research/07-integer-programming#4. Branch and bound|Branch and bound]]
   - [[operations-research/07-integer-programming#5. Cutting planes, and what solvers actually do|5. Cutting planes, and what solvers actually do]]
   - [[operations-research/07-integer-programming#6. Formulation strength|6. Formulation strength]]
   - [[operations-research/07-integer-programming#7. Why it's hard|7. Why it's hard]]
   - [[operations-research/07-integer-programming#Worked example — LP relaxation vs MILP in SciPy|Worked example — LP relaxation vs MILP in SciPy]]
2. **[[facility-planning/02-facility-layout|Facility layout]]**
   - [[facility-planning/02-facility-layout#What a facility layout is|What a facility layout is]]
   - [[facility-planning/02-facility-layout#The principles of a good layout|The principles of a good layout]]
   - [[facility-planning/02-facility-layout#Product layout: a line for one thing|Product layout: a line for one thing]]
   - [[facility-planning/02-facility-layout#Process layout: put the same kind together|Process layout: put the same kind together]]
   - [[facility-planning/02-facility-layout#Two more: the fixed place and the cell|Two more: the fixed place and the cell]]
   - [[facility-planning/02-facility-layout#Which one? Count how many, and how many kinds|Which one? Count how many, and how many kinds]]
   - [[facility-planning/02-facility-layout#Worked example 1: three jobs, three layouts|Worked example 1: three jobs, three layouts]]
   - [[facility-planning/02-facility-layout#How many machines do we need?|How many machines do we need?]]
   - [[facility-planning/02-facility-layout#Worked example 2: Ngozi's sewing machines|Worked examples]] (2)
   - [[facility-planning/02-facility-layout#Balancing a line: the beat|Balancing a line: the beat]]
   - [[facility-planning/02-facility-layout#Worked example 4: a line for skirts|Worked example 4: a line for skirts]]
   - [[facility-planning/02-facility-layout#How far does everything walk?|How far does everything walk?]]
   - [[facility-planning/02-facility-layout#Worked example 5: which plan is better?|Worked example 5: which plan is better?]]
   - [[facility-planning/02-facility-layout#Facility layout on one page|Facility layout on one page]]
3. **[[facility-planning/03-material-handling-systems-design|Material handling systems design]]**
   - [[facility-planning/03-material-handling-systems-design#What material handling is|What material handling is]]
   - [[facility-planning/03-material-handling-systems-design#Six questions before you buy anything|Six questions before you buy anything]]
   - [[facility-planning/03-material-handling-systems-design#Ten principles|Ten principles]]
   - [[facility-planning/03-material-handling-systems-design#The unit load: many as one|The unit load: many as one]]
   - [[facility-planning/03-material-handling-systems-design#Worked example 1: cartons on a pallet|Worked example 1: cartons on a pallet]]
   - [[facility-planning/03-material-handling-systems-design#The families of equipment|The families of equipment]]
   - [[facility-planning/03-material-handling-systems-design#Which family? Look at the road|Which family? Look at the road]]
   - [[facility-planning/03-material-handling-systems-design#Worked example 2: how many forklifts?|Worked examples]] (4)
   - [[facility-planning/03-material-handling-systems-design#When people do the lifting|When people do the lifting]]
   - [[facility-planning/03-material-handling-systems-design#Designing the system, step by step|Designing the system, step by step]]
   - [[facility-planning/03-material-handling-systems-design#Material handling on one page|Material handling on one page]]
4. **[[facility-planning/04-analytical-layout-procedures|Analytical solution procedures for layout]]**
   - [[facility-planning/04-analytical-layout-procedures#What an analytical layout procedure is|What an analytical layout procedure is]]
   - [[facility-planning/04-analytical-layout-procedures#The from-to chart: who sends how much to whom|The from-to chart: who sends how much to whom]]
   - [[facility-planning/04-analytical-layout-procedures#Worked example 1: from three routes to one chart|Worked example 1: from three routes to one chart]]
   - [[facility-planning/04-analytical-layout-procedures#What the chart tells you about a line|What the chart tells you about a line]]
   - [[facility-planning/04-analytical-layout-procedures#Worked example 2: two orders for one line|Worked example 2: two orders for one line]]
   - [[facility-planning/04-analytical-layout-procedures#The relationship chart: what trips can't tell|The relationship chart: what trips can't tell]]
   - [[facility-planning/04-analytical-layout-procedures#Worked example 3: who goes first?|Worked example 3: who goes first?]]
   - [[facility-planning/04-analytical-layout-procedures#The relationship diagram: draw it before you measure it|The relationship diagram: draw it before you measure it]]
   - [[facility-planning/04-analytical-layout-procedures#Systematic Layout Planning: all of it in order|Systematic Layout Planning: all of it in order]]
   - [[facility-planning/04-analytical-layout-procedures#Worked example 4: improve a plan by swapping|Worked example 4: improve a plan by swapping]]
   - [[facility-planning/04-analytical-layout-procedures#Is it the best, or only the end of the road?|Is it the best, or only the end of the road?]]
   - [[facility-planning/04-analytical-layout-procedures#Analytical layout on one page|Analytical layout on one page]]
5. **[[facility-planning/05-computerised-layout-approaches|Computerised layout approaches]]**
   - [[facility-planning/05-computerised-layout-approaches#What a computerised layout approach is|What a computerised layout approach is]]
   - [[facility-planning/05-computerised-layout-approaches#What you must give the computer|What you must give the computer]]
   - [[facility-planning/05-computerised-layout-approaches#CRAFT: swap, measure, repeat|CRAFT: swap, measure, repeat]]
   - [[facility-planning/05-computerised-layout-approaches#Worked example 1: the middle of a crooked department|Worked examples]] (2)
   - [[facility-planning/05-computerised-layout-approaches#Where CRAFT goes wrong|Where CRAFT goes wrong]]
   - [[facility-planning/05-computerised-layout-approaches#CORELAP: the most important one first|CORELAP: the most important one first]]
   - [[facility-planning/05-computerised-layout-approaches#Worked example 3: CORELAP builds the clinic|Worked example 3: CORELAP builds the clinic]]
   - [[facility-planning/05-computerised-layout-approaches#ALDEP: throw the dice, many times|ALDEP: throw the dice, many times]]
   - [[facility-planning/05-computerised-layout-approaches#Worked example 4: score a plan as ALDEP does|Worked example 4: score a plan as ALDEP does]]
   - [[facility-planning/05-computerised-layout-approaches#Simulated annealing: sometimes accept a worse plan|Simulated annealing: sometimes accept a worse plan]]
   - [[facility-planning/05-computerised-layout-approaches#Worked example 5: out of the valley|Worked example 5: out of the valley]]
   - [[facility-planning/05-computerised-layout-approaches#A program that swaps and starts again|A program that swaps and starts again]]
   - [[facility-planning/05-computerised-layout-approaches#Before you believe the plan|Before you believe the plan]]
   - [[facility-planning/05-computerised-layout-approaches#Computerised layout on one page|Computerised layout on one page]]

## Whole papers and mock exams

For timed practice, sit a whole paper closed-book, then mark it with the worked answers.

- [[old-unilag-systems-engineering/500l/ssg-525-mock-exam-1|Mock Exam 1: a depot for three towns, a paint room and sheets for a hospital]]
- [[old-unilag-systems-engineering/500l/ssg-525-mock-exam-2|Mock Exam 2: fire stations, soap on pallets and a restaurant built room by room]]
- [[old-unilag-systems-engineering/500l/ssg-525-mock-exam-3|Mock Exam 3: a line for lamps, one forklift or two, and a cold store for fish]]

## About this page

The details come from the old UNILAG B.Sc. Systems Engineering curriculum. Where one line of the outline named several topics, each one is listed on its own. The topics are listed in the order you learn them, which is not always the order of the official outline. A topic whose lesson isn't written yet opens its Coming soon page. A topic marked *coming soon* gets its parts listed once its lesson is written. *(Asked in past papers)* is only shown where a question bank has a question on it.

Back to [[old-unilag-systems-engineering/index|all courses]].
