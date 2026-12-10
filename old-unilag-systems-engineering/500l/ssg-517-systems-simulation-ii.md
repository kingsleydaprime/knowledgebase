---
id: 1ceb0fb4-0d13-4325-8c76-ec5ad5321203
kind: guide
---

# SSG 517: Systems Simulation II

**This page lists every topic in SSG 517's course outline, and each topic links to the lesson that teaches it.**

Below the list, each topic has its own section: the sub-topics it is made of, each linked straight to the part of the lesson that teaches it, and the past exam questions on it with worked answers.

- **Level:** 500 Level, first semester
- **Units:** 3
- **Status:** Compulsory
- **Prerequisite:** SSG 437

## Topics

1. [[systems-simulation/09-discrete-event-simulation|Discrete event simulation]]
2. [[systems-simulation/10-queueing-systems-1|Simulating service systems]]
3. [[systems-simulation/23-gpss-1|Principles of simulation languages]]
4. [[systems-simulation/23-gpss-1|GPSS/H]]
5. [[systems-simulation/25-model-building-1|Simulating production systems]]
6. [[systems-simulation/27-input-analysis-1|Analysis of simulation input data]]
7. [[systems-simulation/31-verification-and-validation-1|Model validation]]
8. [[systems-simulation/34-output-analysis|Analysis of simulation output data]]
9. [[systems-simulation/35-arena-1|Arena]]
10. [[systems-simulation/39-slx|SLX]]
11. [[systems-simulation/40-promodel|ProModel]]
12. [[systems-simulation/41-extend|Extend]]

## Discrete event simulation

What this topic is made of, in the order the lessons teach it. *(Asked in past papers)* marks the parts the question bank has questions on.

- **[[systems-simulation/09-discrete-event-simulation#The four building blocks|The four building blocks]]**: Events, state variables, the clock and the event list make up a discrete-event model.
- **[[systems-simulation/09-discrete-event-simulation#How the clock moves|How the clock moves]]**: The clock jumps straight from one event to the next, skipping the time in between.
- **[[systems-simulation/09-discrete-event-simulation#Example: a one-teller bank, by hand|A one-teller bank by hand]]**: Arrivals and service times stepped through in a table, event by event.

Quick checks at the end of each lesson: [[systems-simulation/09-discrete-event-simulation#Check your understanding|Discrete-Event Simulation]].

## Simulating service systems

What this topic is made of, in the order the lessons teach it. *(Asked in past papers)* marks the parts the question bank has questions on.

- **[[systems-simulation/10-queueing-systems-1#What a queueing system is|What a queueing system is]]** *(asked in past papers)*: Customers arrive, wait in a line and are served, and the model tracks the waiting.
- **[[systems-simulation/10-queueing-systems-1#The seven characteristics|The seven characteristics]]**: Calling population, capacity, arrivals, service time, inter-arrival time, queue behaviour and queue discipline describe any queue.
- **[[systems-simulation/11-queueing-systems-2#Queue discipline|Queue discipline]]**: The rule for who is served next: first come first served, last in first out, or priority.
- **[[systems-simulation/11-queueing-systems-2#Kendall's notation|Kendall's notation]]** *(asked in past papers)*: A short code such as M/M/1 says how arrivals and service behave and how many servers there are.

Practice questions written from the lessons, with worked answers:

- [[systems-simulation/ssg-517-question-bank#Q2: a bank branch with long queues|SSG 418 Q2: a bank branch with long queues]]
- [[systems-simulation/ssg-517-question-bank#Q3: a traffic intersection with lights|SSG 418 Q3: a traffic intersection with lights]]
- [[systems-simulation/ssg-517-question-bank#Q5: hospital ICU beds|SSG 418 Q5: hospital ICU beds]]

Quick checks at the end of each lesson: [[systems-simulation/10-queueing-systems-1#Check your understanding|Queueing Systems 1: Configurations and Characteristics]], [[systems-simulation/11-queueing-systems-2#Check your understanding|Queueing Systems 2: Behaviour, Discipline and Kendall's Notation]].

## Principles of simulation languages

What this topic is made of, in the order the lessons teach it. *(Asked in past papers)* marks the parts the question bank has questions on.

- **[[systems-simulation/23-gpss-1#What GPSS/H is|What GPSS/H is]]**: GPSS/H is a simulation language where transactions flow through blocks.
- **[[systems-simulation/23-gpss-1#Facility and storage|Facility and storage]]**: A facility serves one at a time; a storage holds several at once.
- **[[systems-simulation/23-gpss-1#The main blocks|The main blocks]]**: GENERATE, QUEUE, SEIZE, ADVANCE, RELEASE and TERMINATE build most models.

Quick checks at the end of each lesson: [[systems-simulation/23-gpss-1#Check your understanding|GPSS/H 1: Transactions, Resources and Blocks]].

## GPSS/H

What this topic is made of, in the order the lessons teach it. *(Asked in past papers)* marks the parts the question bank has questions on.

- **[[systems-simulation/23-gpss-1#The heart of a single-server queue|The heart of a single-server queue]]**: The block sequence every single-server queue in GPSS/H is built on.
- **[[systems-simulation/24-gpss-2#Model 1: the castings and the drill|The castings and drill model]]**: A first full GPSS/H model and how to read its report.
- **[[systems-simulation/24-gpss-2#Model 2: a simple telephone system|A telephone system model]]**: A second model with calls that can be blocked.

Quick checks at the end of each lesson: [[systems-simulation/23-gpss-1#Check your understanding|GPSS/H 1: Transactions, Resources and Blocks]], [[systems-simulation/24-gpss-2#Check your understanding|GPSS/H 2: Two Complete Models]].

## Simulating production systems

What this topic is made of, in the order the lessons teach it. *(Asked in past papers)* marks the parts the question bank has questions on.

- **[[systems-simulation/25-model-building-1#The eight steps|The eight steps of model building]]** *(asked in past papers)*: From defining the problem through building, checking and using the model.
- **[[systems-simulation/26-model-building-2#The case|The production control case]]** *(asked in past papers)*: A worked factory model: its data, logic and the questions it answers.
- **[[systems-simulation/26-model-building-2#Collecting data well|Collecting data well]]** *(asked in past papers)*: Data for the model comes from records, timing studies and the people who do the work.

Past questions, with worked answers:

- [[systems-simulation/ssg-517-question-bank#Question 1: a manufacturing system|2025/26 Q1: a manufacturing system]]
- [[systems-simulation/ssg-517-question-bank#Question 5: developing a smart microgrid model|2025/26 Q5: developing a smart microgrid model]]

Practice questions written from the lessons, with worked answers:

- [[systems-simulation/ssg-517-question-bank#Q1 (repeated as Q8): a car assembly line|SSG 418 Q1: a car assembly line]]

Quick checks at the end of each lesson: [[systems-simulation/25-model-building-1#Check your understanding|Model Building 1: The Eight Steps and the Questions to Ask]], [[systems-simulation/26-model-building-2#Check your understanding|Model Building 2: The Production Control Case]].

## Analysis of simulation input data

What this topic is made of, in the order the lessons teach it. *(Asked in past papers)* marks the parts the question bank has questions on.

- **[[systems-simulation/27-input-analysis-1#The four steps|The four steps of input analysis]]** *(asked in past papers)*: Collect the data, pick a distribution, estimate its parameters and test the fit.
- **[[systems-simulation/28-input-analysis-2#Matching data to a distribution|Choosing a distribution]]** *(asked in past papers)*: The shape of the data and how it arises suggest which distribution to try.
- **[[systems-simulation/29-input-analysis-3#What the four challenges are|The four challenges]]** *(asked in past papers)*: Little data, odd distributions, data that changes over time, and correlated data.
- **[[systems-simulation/30-collecting-and-preparing-data#The preprocessing framework|Collecting and preparing data]]** *(asked in past papers)*: Where data comes from, what goes wrong with it, and how to clean it before use.

Past questions, with worked answers:

- [[systems-simulation/ssg-517-question-bank#Question 3: input modelling for urban traffic|2025/26 Q3: input modelling for urban traffic]]
- [[systems-simulation/ssg-517-question-bank#Question 4: data challenges in a hospital model|2025/26 Q4: data challenges in a hospital model]]
- [[systems-simulation/ssg-517-question-bank#SSG 517, 2024/25 paper: data collection|2024/25: data collection for a hospital and a kiosk]]

Practice questions written from the lessons, with worked answers:

- [[systems-simulation/ssg-517-question-bank#Q4: delivery times under uncertain weather|SSG 418 Q4: delivery times under uncertain weather]]

Quick checks at the end of each lesson: [[systems-simulation/27-input-analysis-1#Check your understanding|Input Analysis 1: Garbage In, Garbage Out, and the Four Steps]], [[systems-simulation/28-input-analysis-2#Check your understanding|Input Analysis 2: Choosing a Distribution]], [[systems-simulation/29-input-analysis-3#Check your understanding|Input Analysis 3: Four Common Data Challenges]], [[systems-simulation/30-collecting-and-preparing-data#Check your understanding|Collecting and Preparing Data]].

## Model validation

What this topic is made of, in the order the lessons teach it. *(Asked in past papers)* marks the parts the question bank has questions on.

- **[[systems-simulation/31-verification-and-validation-1#Verification and validation compared|Verification and validation]]** *(asked in past papers)*: Verification asks if the model was built right; validation asks if the right model was built.
- **[[systems-simulation/31-verification-and-validation-1#Verification techniques|Verification techniques]]** *(asked in past papers)*: Tracing, stepping through and checking against hand calculations.
- **[[systems-simulation/32-verification-and-validation-2#The validation methods|The validation methods]]** *(asked in past papers)*: Face validity, testing assumptions and comparing outputs with the real system.
- **[[systems-simulation/32-verification-and-validation-2#Calibration|Calibration]]** *(asked in past papers)*: Adjusting the model until its outputs match the real system's.
- **[[systems-simulation/33-verification-and-validation-3#Credibility costs money|The limits of validation]]** *(asked in past papers)*: No model is fully valid; more confidence costs more time and money.

Past questions, with worked answers:

- [[systems-simulation/ssg-517-question-bank#Question 2: credibility of a logistics model|2025/26 Q2: credibility of a logistics model]]

Quick checks at the end of each lesson: [[systems-simulation/31-verification-and-validation-1#Check your understanding|Verification and Validation 1: Built Right, and the Right Model]], [[systems-simulation/32-verification-and-validation-2#Check your understanding|Verification and Validation 2: Validation Methods and Calibration]], [[systems-simulation/33-verification-and-validation-3#Check your understanding|Verification and Validation 3: Errors, Bounds of Validity and Credibility]].

## Analysis of simulation output data

What this topic is made of, in the order the lessons teach it. *(Asked in past papers)* marks the parts the question bank has questions on.

- **[[systems-simulation/34-output-analysis#Replications|Replications]]**: A model is run many times with different random numbers, because one run proves little.
- **[[systems-simulation/34-output-analysis#Confidence intervals|Confidence intervals]]**: A range that very likely holds the true average, worked from the replications.
- **[[systems-simulation/34-output-analysis#How long to run|How long to run]]**: Warm-up is thrown away and the run made long enough for steady results.

Practice questions written from the lessons, with worked answers:

- [[systems-simulation/ssg-517-question-bank#Q6: core concepts|SSG 418 Q6: core concepts]]

Quick checks at the end of each lesson: [[systems-simulation/34-output-analysis#Check your understanding|Output Analysis]].

## Arena

What this topic is made of, in the order the lessons teach it. *(Asked in past papers)* marks the parts the question bank has questions on.

- **[[systems-simulation/35-arena-1#Flowchart modules and data modules|Flowchart and data modules]]**: Arena models are drawn from flowchart modules and filled in with data modules.
- **[[systems-simulation/36-arena-2#The five entity states|The event calendar and entity states]]**: Arena tracks each entity as active, ready, time-delayed, condition-delayed or dormant.
- **[[systems-simulation/37-arena-3#Building it, step by step|The bank model]]** *(asked in past papers)*: A bank queue built in Arena, then checked against queueing theory.
- **[[systems-simulation/38-arena-4#Modelling balking|Branching and balking]]**: Customers who see a long queue and leave are modelled with a decide module.

Past questions, with worked answers:

- [[systems-simulation/ssg-517-question-bank#Question 6: a bank queue in Arena|2025/26 Q6: a bank queue in Arena]]

Quick checks at the end of each lesson: [[systems-simulation/35-arena-1#Check your understanding|Arena 1: The Environment, Modules and Functions]], [[systems-simulation/36-arena-2#Check your understanding|Arena 2: How Time Works and the Activity Diagram]], [[systems-simulation/37-arena-3#Check your understanding|Arena 3: Building and Running a Single-Server Queue]], [[systems-simulation/38-arena-4#Check your understanding|Arena 4: Branching, Balking and Arena's Other Tools]].

## Whole papers and mock exams

For timed practice, sit a whole paper closed-book, then mark it with the worked answers.

- [[systems-simulation/ssg-517-question-bank#SSG 517, 2025/26 paper|The SSG 517 2025/26 paper]]
- [[systems-simulation/ssg-517-question-bank#SSG 517, 2024/25 paper: data collection|The 2024/25 paper]]
- [[systems-simulation/ssg-517-question-bank#SSG 418 practice questions|SSG 418 practice questions]]
- [[systems-simulation/ssg-517-question-bank#Likely questions beyond these papers|Likely questions beyond these papers]]

## About this page

The details come from the old UNILAG B.Sc. Systems Engineering curriculum. Where one line of the outline named several topics, each one is listed on its own. The topics are listed in the order you learn them, which is not always the order of the official outline. A topic marked *not written yet* has no lesson in the vault yet. The sub-topics under each topic come from its lessons; a topic whose lesson is still *Coming soon* gets its sub-topics once the lesson is written. *(Asked in past papers)* is only shown where a question bank has a question on it.

Back to [[old-unilag-systems-engineering/index|all courses]].
