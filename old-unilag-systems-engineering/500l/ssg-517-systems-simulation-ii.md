---
id: 1ceb0fb4-0d13-4325-8c76-ec5ad5321203
kind: guide
---

# SSG 517: Systems Simulation II

**This page is the contents of SSG 517: every topic in the course outline, the lessons that teach it, and every part of each lesson you read.**

- **Level:** 500 Level, first semester
- **Units:** 3
- **Status:** Compulsory
- **Prerequisite:** SSG 437

## Topics

Read the topics in order. Under each topic is every part you read, in the order the lessons teach it, and each one links straight to it. Where a line says *worked examples*, start at the first one and work through them all.

1. **[[systems-simulation/09-discrete-event-simulation|Discrete event simulation]]**
   - [[systems-simulation/09-discrete-event-simulation#What discrete-event simulation is|The four building blocks]]
   - [[systems-simulation/09-discrete-event-simulation#The traffic light|The traffic light]]
   - [[systems-simulation/09-discrete-event-simulation#How the clock moves|How the clock moves]]
   - [[systems-simulation/09-discrete-event-simulation#Worked example 1: a one-teller bank, by hand|Worked examples]] (7): start at the first and work through all 7
   - [[systems-simulation/09-discrete-event-simulation#Limits: constant between events is an assumption|Limits: constant between events is an assumption]]
2. **[[systems-simulation/10-queueing-systems-1|Simulating service systems]]**
   - [[systems-simulation/10-queueing-systems-1#What a queueing system is|What a queueing system is]] *(asked in past papers)*
   - [[systems-simulation/10-queueing-systems-1#The three major events|The three major events]]
   - [[systems-simulation/10-queueing-systems-1#Configurations|Configurations]]
   - [[systems-simulation/10-queueing-systems-1#The seven characteristics: timing and the line|The seven characteristics]]
   - [[systems-simulation/10-queueing-systems-1#Worked example 1: from an arrival rate to a mean gap|Worked examples]] (6): start at the first and work through all 6
   - [[systems-simulation/10-queueing-systems-1#Limits: averages hide the bunching that makes queues|Limits: averages hide the bunching that makes queues]]
   - [[systems-simulation/11-queueing-systems-2#Queue discipline|Queue discipline]]
   - [[systems-simulation/11-queueing-systems-2#Kendall's notation|Kendall's notation]] *(asked in past papers)*
   - [[systems-simulation/11-queueing-systems-2#Reading some examples|Worked examples]] (9): start at the first and work through all 9
   - [[systems-simulation/11-queueing-systems-2#Limits: a code names the shapes, not the rates|Limits: a code names the shapes, not the rates]]
3. **[[systems-simulation/23-gpss-1|Principles of simulation languages]]**
   - [[systems-simulation/23-gpss-1#What GPSS/H is|What GPSS/H is]]
   - [[systems-simulation/23-gpss-1#The elements of a GPSS/H model|The elements of a GPSS/H model]]
   - [[systems-simulation/23-gpss-1#The elements of a GPSS/H model: control and bookkeeping|The elements of a GPSS/H model: control and bookkeeping]]
   - [[systems-simulation/23-gpss-1#Facility and storage|Facility and storage]]
   - [[systems-simulation/23-gpss-1#The main blocks|The main blocks]]
   - [[systems-simulation/23-gpss-1#Worked example 1: reading A,B operands on the drill|Worked examples]] (2): start at the first and work through all 2
4. **[[systems-simulation/23-gpss-1|GPSS/H]]**
   - [[systems-simulation/23-gpss-1#Worked example 2: one casting through the heart of the queue|Worked examples]] (2): start at the first and work through all 2
   - [[systems-simulation/23-gpss-1#Limits: blocks move transactions, GPSS keeps the clock|Limits: blocks move transactions, GPSS keeps the clock]]
   - [[systems-simulation/24-gpss-2#Worked example 1: the castings and the drill|The castings and drill model]]
   - [[systems-simulation/24-gpss-2#Reading the report|Reading the report]]
   - [[systems-simulation/24-gpss-2#Worked example 2: a simple telephone system|Worked examples]] (4): start at the first and work through all 4
   - [[systems-simulation/24-gpss-2#Limits: one report is one random sample|Limits: one report is one random sample]]
5. **[[systems-simulation/25-model-building-1|Simulating production systems]]**
   - [[systems-simulation/25-model-building-1#The eight steps|The eight steps of model building]] *(asked in past papers)*
   - [[systems-simulation/25-model-building-1#The eight steps: checking and using the model|The eight steps: checking and using the model]]
   - [[systems-simulation/25-model-building-1#Step 1 in practice|Step 1 in practice]]
   - [[systems-simulation/25-model-building-1#Ways to write the model down|Ways to write the model down]]
   - [[systems-simulation/25-model-building-1#Worked example 1: the job shop through all eight steps|Worked examples]] (8): start at the first and work through all 8
   - [[systems-simulation/25-model-building-1#Limits: eight steps, still a loop in practice|Limits: eight steps, still a loop in practice]]
   - [[systems-simulation/26-model-building-2#What the production control case is|The production control case]] *(asked in past papers)*
   - [[systems-simulation/26-model-building-2#Collecting data well|Collecting data well]] *(asked in past papers)*
   - [[systems-simulation/26-model-building-2#Worked example 1: the case table, and what each input averages|Worked examples]] (2): start at the first and work through all 2
   - [[systems-simulation/26-model-building-2#How the logic works|How the logic works]]
   - [[systems-simulation/26-model-building-2#The performance questions|The performance questions]]
   - [[systems-simulation/26-model-building-2#Worked example 2: stock falling to the restart point|Worked examples]] (2): start at the first and work through all 2
   - [[systems-simulation/26-model-building-2#How the parts affect each other|How the parts affect each other]]
   - [[systems-simulation/26-model-building-2#Worked example 3: a service level from four demands|Worked examples]] (2): start at the first and work through all 2
   - [[systems-simulation/26-model-building-2#An assumption to defend|An assumption to defend]]
   - [[systems-simulation/26-model-building-2#Limits: the table is a teaching case, not your factory|Limits: the table is a teaching case, not your factory]]
6. **[[systems-simulation/27-input-analysis-1|Analysis of simulation input data]]**
   - [[systems-simulation/27-input-analysis-1#The four steps|The four steps of input analysis]] *(asked in past papers)*
   - [[systems-simulation/27-input-analysis-1#Look at the data first|Look at the data first]]
   - [[systems-simulation/27-input-analysis-1#Worked example 1: reading a histogram shape first|Worked examples]] (7): start at the first and work through all 7
   - [[systems-simulation/27-input-analysis-1#Limits: pictures suggest, tests check, samples mislead|Limits: pictures suggest, tests check, samples mislead]]
   - [[systems-simulation/28-input-analysis-2#Worked example 2: matching data to a distribution|Worked examples]] (5): start at the first and work through all 5
   - [[systems-simulation/28-input-analysis-2#Limits: a shortlist is a starting point, not a proof|Limits: a shortlist is a starting point, not a proof]]
   - [[systems-simulation/29-input-analysis-3#What the four challenges are|The four challenges]] *(asked in past papers)*
   - [[systems-simulation/29-input-analysis-3#1. Little or no data|1. Little or no data]]
   - [[systems-simulation/29-input-analysis-3#2. Nonstandard or mixture distributions|2. Nonstandard or mixture distributions]]
   - [[systems-simulation/29-input-analysis-3#3. Nonstationary data|3. Nonstationary data]]
   - [[systems-simulation/29-input-analysis-3#4. Multivariate or correlated data|4. Multivariate or correlated data]]
   - [[systems-simulation/29-input-analysis-3#Why ignoring correlation is dangerous|Why ignoring correlation is dangerous]]
   - [[systems-simulation/29-input-analysis-3#Worked example 1: no records, one expert|Worked examples]] (8): start at the first and work through all 8
   - [[systems-simulation/29-input-analysis-3#Limits: fixes are models too, with their own risks|Limits: fixes are models too, with their own risks]]
   - [[systems-simulation/30-collecting-and-preparing-data#The preprocessing framework|Collecting and preparing data]] *(asked in past papers)*
   - [[systems-simulation/30-collecting-and-preparing-data#Worked example 1: a hospital data plan, station by station|Worked examples]] (8): start at the first and work through all 8
   - [[systems-simulation/30-collecting-and-preparing-data#Limits: more data, carefully gathered, still finite|Limits: more data, carefully gathered, still finite]]
7. **[[systems-simulation/31-verification-and-validation-1|Model validation]]**
   - [[systems-simulation/31-verification-and-validation-1#Verification and validation compared|Verification and validation]] *(asked in past papers)*
   - [[systems-simulation/31-verification-and-validation-1#Verification techniques|Verification techniques]] *(asked in past papers)*
   - [[systems-simulation/31-verification-and-validation-1#Tracing, stepping and breakpoints|Tracing, stepping and breakpoints]]
   - [[systems-simulation/31-verification-and-validation-1#Worked example 1: the lab percentage that verification catches|Worked examples]] (3): start at the first and work through all 3
   - [[systems-simulation/31-verification-and-validation-1#Limits: checks earn trust, they do not finish it|Limits: checks earn trust, they do not finish it]]
   - [[systems-simulation/32-verification-and-validation-2#The validation methods|The validation methods]] *(asked in past papers)*
   - [[systems-simulation/32-verification-and-validation-2#Face validity, more closely|Face validity, more closely]]
   - [[systems-simulation/32-verification-and-validation-2#The three-step approach|The three-step approach]]
   - [[systems-simulation/32-verification-and-validation-2#Calibration|Calibration]] *(asked in past papers)*
   - [[systems-simulation/32-verification-and-validation-2#The calibration loop|The calibration loop]]
   - [[systems-simulation/32-verification-and-validation-2#Calibrating a delivery model|Calibrating a delivery model]]
   - [[systems-simulation/32-verification-and-validation-2#Worked example 1: checking a bank model against its formula|Worked examples]] (6): start at the first and work through all 6
   - [[systems-simulation/32-verification-and-validation-2#Limits: validation is evidence, not a certificate|Limits: validation is evidence, not a certificate]]
   - [[systems-simulation/33-verification-and-validation-3#Credibility costs money|The limits of validation]] *(asked in past papers)*
   - [[systems-simulation/33-verification-and-validation-3#Worked example 3: buying credibility round by round|Worked examples]] (2): start at the first and work through all 2
   - [[systems-simulation/33-verification-and-validation-3#Limits: validity is a range with a price tag|Limits: validity is a range with a price tag]]
8. **[[systems-simulation/34-output-analysis|Analysis of simulation output data]]**
   - [[systems-simulation/34-output-analysis#Replications|Replications]]
   - [[systems-simulation/34-output-analysis#Worked example 1: five replications described|Worked examples]] (2): start at the first and work through all 2
   - [[systems-simulation/34-output-analysis#Worked example 2: a confidence interval from ten replications|Worked examples]] (4): start at the first and work through all 4
   - [[systems-simulation/34-output-analysis#Hypothesis testing and optimisation|Hypothesis testing and optimisation]]
   - [[systems-simulation/34-output-analysis#How long to run|How long to run]]
   - [[systems-simulation/34-output-analysis#The challenges|The challenges]]
   - [[systems-simulation/34-output-analysis#Worked example 4: buying a narrower interval, and warming up|Worked example 4: buying a narrower interval, and warming up]]
   - [[systems-simulation/34-output-analysis#Limits: statistics discipline runs, they do not create them|Limits: statistics discipline runs, they do not create them]]
9. **[[systems-simulation/35-arena-1|Arena]]**
   - [[systems-simulation/35-arena-1#The main modules|Flowchart and data modules]]
   - [[systems-simulation/35-arena-1#Worked example 3: writing two functions from scratch|Worked examples]] (3): start at the first and work through all 3
   - [[systems-simulation/35-arena-1#Limits: the screen is a language, not just a drawing|Limits: the screen is a language, not just a drawing]]
   - [[systems-simulation/36-arena-2#The five entity states|The event calendar and entity states]]
   - [[systems-simulation/36-arena-2#The run controller|The run controller]]
   - [[systems-simulation/36-arena-2#Worked example 3: the activity diagram|Worked examples]] (3): start at the first and work through all 3
   - [[systems-simulation/36-arena-2#Limits: the calendar is exact, the model is still a sketch|Limits: the calendar is exact, the model is still a sketch]]
   - [[systems-simulation/37-arena-3#Worked example 1: building the bank in seven steps|Worked examples]] (4): start at the first and work through all 4
   - [[systems-simulation/37-arena-3#Reading the output|Reading the output]]
   - [[systems-simulation/37-arena-3#Worked example 3: checking against theory|Worked examples]] (3): start at the first and work through all 3
   - [[systems-simulation/37-arena-3#Limits: three modules, a long list of settings|Limits: three modules, a long list of settings]]
   - [[systems-simulation/38-arena-4#Modelling balking|Branching and balking]]
   - [[systems-simulation/38-arena-4#Worked example 3: four arrivals meet the balking rule|Worked example 3: four arrivals meet the balking rule]]
   - [[systems-simulation/38-arena-4#Arena's other tools|Arena's other tools]]
   - [[systems-simulation/38-arena-4#Worked example 4: choosing the tool for three jobs|Worked example 4: choosing the tool for three jobs]]
   - [[systems-simulation/38-arena-4#Putting the subject together|Putting the subject together]]
   - [[systems-simulation/38-arena-4#Limits: branches count paths, they do not explain them|Limits: branches count paths, they do not explain them]]
10. **[[systems-simulation/39-slx|SLX]]**
   - [[systems-simulation/39-slx#What SLX is|What SLX is]]
   - [[systems-simulation/39-slx#The paradigm: entities through blocks|The paradigm: entities through blocks]]
   - [[systems-simulation/39-slx#Worked example 1: the bank trace, in SLX paradigm form|Worked examples]] (2): start at the first and work through all 2
   - [[systems-simulation/39-slx#Runnable check: the same model in Python|Runnable check: the same model in Python]]
   - [[systems-simulation/39-slx#Runnable check continued: the code|Runnable check continued: the code]]
   - [[systems-simulation/39-slx#Runnable check continued: what it prints|Runnable check continued: what it prints]]
   - [[systems-simulation/39-slx#Worked example 2: checking the paradigm against lesson 14's formula|Worked examples]] (3): start at the first and work through all 3
11. **[[systems-simulation/40-promodel|ProModel]]**
   - [[systems-simulation/40-promodel#What ProModel is|What ProModel is]]
   - [[systems-simulation/40-promodel#The paradigm: places, paths and seized resources|The paradigm: places, paths and seized resources]]
   - [[systems-simulation/40-promodel#Worked example 1: the bank as four locations|Worked examples]] (2): start at the first and work through all 2
   - [[systems-simulation/40-promodel#Runnable check: the same locations in Python|Runnable check: the same locations in Python]]
   - [[systems-simulation/40-promodel#Runnable check continued: the code|Runnable check continued: the code]]
   - [[systems-simulation/40-promodel#Runnable check continued: what it prints|Runnable check continued: what it prints]]
   - [[systems-simulation/40-promodel#Worked example 2: importing lesson 37's bank, exporting its check|Worked examples]] (3): start at the first and work through all 3
12. **[[systems-simulation/41-extend|Extend]]**
   - [[systems-simulation/41-extend#What Extend is|What Extend is]]
   - [[systems-simulation/41-extend#The paradigm: library blocks, connected and nested|The paradigm: library blocks, connected and nested]]
   - [[systems-simulation/41-extend#Worked example 1: the bank as four blocks|Worked examples]] (2): start at the first and work through all 2
   - [[systems-simulation/41-extend#Runnable check: the same blocks in Python|Runnable check: the same blocks in Python]]
   - [[systems-simulation/41-extend#Runnable check continued: the code|Runnable check continued: the code]]
   - [[systems-simulation/41-extend#Runnable check continued: what it prints|Runnable check continued: what it prints]]
   - [[systems-simulation/41-extend#Worked example 2: opening the Queue+Server tile|Worked examples]] (3): start at the first and work through all 3

## Whole papers and mock exams

For timed practice, sit a whole paper closed-book, then mark it with the worked answers.

- [[systems-simulation/ssg-517-question-bank#SSG 517, 2025/26 paper|The SSG 517 2025/26 paper]]
- [[systems-simulation/ssg-517-question-bank#SSG 517, 2024/25 paper: data collection|The 2024/25 paper]]
- [[systems-simulation/ssg-517-question-bank#SSG 418 practice questions|SSG 418 practice questions]]
- [[systems-simulation/ssg-517-question-bank#Likely questions beyond these papers|Likely questions beyond these papers]]

## About this page

The details come from the old UNILAG B.Sc. Systems Engineering curriculum. Where one line of the outline named several topics, each one is listed on its own. The topics are listed in the order you learn them, which is not always the order of the official outline. A topic whose lesson isn't written yet opens its Coming soon page. A topic marked *coming soon* gets its parts listed once its lesson is written. *(Asked in past papers)* is only shown where a question bank has a question on it.

Back to [[old-unilag-systems-engineering/index|all courses]].
