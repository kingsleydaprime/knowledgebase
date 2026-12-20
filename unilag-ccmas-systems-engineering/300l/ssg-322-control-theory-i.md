---
id: 4e0c7d2f-11b8-4e17-82ce-31c7faf489e1
kind: guide
---

# SSG 322: Control Theory I

**This page is the contents of SSG 322: every topic in the course content, the lessons that teach it, and every part of each lesson you read.**

- **Level:** 300 Level, second semester
- **Units:** 2
- **Status:** Elective

## Topics

Read the topics in order. Under each topic is every part you read, in the order the lessons teach it, and each one links straight to it. Where a line says *worked examples*, start at the first one and work through them all.

1. **[[control-theory/01-what-control-theory-is-1|Dynamic systems]]**
   - [[control-theory/01-what-control-theory-is-1#What control theory is|What control theory is]]
   - [[control-theory/01-what-control-theory-is-1#Open loop: decide, apply, hope|Open loop: decide, apply, hope]]
   - [[control-theory/01-what-control-theory-is-1#Closed loop: measure, compare, correct|Closed loop: measure, compare, correct]]
   - [[control-theory/01-what-control-theory-is-1#The cruise control on a hill: the setup|The cruise control on a hill: the setup]]
   - [[control-theory/01-what-control-theory-is-1#The cruise control on a hill: what happens|The cruise control on a hill: what happens]]
   - [[control-theory/01-what-control-theory-is-1#What feedback buys you: disturbances and a wrong model|What feedback buys you: disturbances and a wrong model]]
   - [[control-theory/01-what-control-theory-is-1#What feedback buys you: unstable plants and faster ones|What feedback buys you: unstable plants and faster ones]]
   - [[control-theory/01-what-control-theory-is-1#Worked example 1: a boat, open loop against closed loop on a current|Worked examples]] (6): start at the first and work through all 6
2. **[[control-theory/03-modelling-1|Time-domain and frequency-domain modelling; transfer functions]]**
   - [[control-theory/03-modelling-1#What a model is|What a model is]]
   - [[control-theory/03-modelling-1#The same equation in different clothes|The same equation in different clothes]]
   - [[control-theory/03-modelling-1#Why Laplace|Why Laplace]]
   - [[control-theory/03-modelling-1#The transforms worth knowing|The transforms worth knowing]]
   - [[control-theory/03-modelling-1#The transfer function of the car|The transfer function of the car]]
3. **[[control-theory/55-state-space-1|State-space representation and the matrix exponential]]**
   - [[control-theory/55-state-space-1#What state space is|What state space is]]
   - [[control-theory/55-state-space-1#What "state" really means|What "state" really means]]
   - [[control-theory/55-state-space-1#The suspension in state space|The suspension in state space]]
   - [[control-theory/55-state-space-1#Watching the state move|Watching the state move]]
   - [[control-theory/55-state-space-1#Many coordinate choices, one system|Many coordinate choices, one system]]
   - [[control-theory/55-state-space-1#Why bother|Why bother]]
   - [[control-theory/55-state-space-1#Many inputs and outputs|Many inputs and outputs]]
   - [[control-theory/55-state-space-1#Worked example 1: a fresh mass, spring and damper in matrices|Worked examples]] (6): start at the first and work through all 6
   - [[control-theory/55-state-space-1#Runnable check: step the state equation|Runnable check: step the state equation]]
4. **[[control-theory/20-time-response-2|Response analysis of second-order systems]]**
   - [[control-theory/20-time-response-2#Second-order systems: the two numbers|Second-order systems: the two numbers]]
   - [[control-theory/20-time-response-2#Second-order systems: the four shapes|Second-order systems: the four shapes]]
   - [[control-theory/20-time-response-2#Reading the poles|Reading the poles]]
   - [[control-theory/20-time-response-2#What each distance means|What each distance means]]
   - [[control-theory/20-time-response-2#Step response specifications|Step response specifications]]
   - [[control-theory/20-time-response-2#The suspension, worked|The suspension, worked]]
   - [[control-theory/20-time-response-2#Two results that shape design|Two results that shape design]]
   - [[control-theory/20-time-response-2#Worked example 4: second-order specifications, worked|Worked examples]] (4): start at the first and work through all 4
5. **[[control-theory/23-stability-1|Routh's method for BIBO stability]]**
   - [[control-theory/23-stability-1#What stability means|What stability means]]
   - [[control-theory/23-stability-1#The three cases|The three cases]]
   - [[control-theory/23-stability-1#Routh–Hurwitz: the free check first|Routh–Hurwitz: the free check first]]
   - [[control-theory/23-stability-1#Worked example 1: the free check, and where it stops|Worked examples]] (2): start at the first and work through all 2
   - [[control-theory/23-stability-1#The Routh array|The Routh array]]
   - [[control-theory/23-stability-1#Worked example 2: counting right-half-plane roots on a cubic|Worked examples]] (2): start at the first and work through all 2
6. **[[control-theory/26-steady-state-error-1|Steady-state error and feedback design]]**
   - [[control-theory/26-steady-state-error-1#What steady-state error is|What steady-state error is]]
   - [[control-theory/26-steady-state-error-1#Test inputs|Test inputs]]
   - [[control-theory/26-steady-state-error-1#The car's missing 1.82 m/s|The car's missing 1.82 m/s]]
   - [[control-theory/26-steady-state-error-1#Worked example 1: a position constant and a scaled step|Worked examples]] (2): start at the first and work through all 2
   - [[control-theory/26-steady-state-error-1#The integrator table|The integrator table]]
   - [[control-theory/26-steady-state-error-1#The three error constants|The three error constants]]
7. **[[control-theory/81-digital-control-1|Discrete-time analysis for digital control]]**
   - [[control-theory/81-digital-control-1#What digital control is|What digital control is]]
   - [[control-theory/81-digital-control-1#Effect 1: the hold adds delay|Effect 1: the hold adds delay]]
   - [[control-theory/81-digital-control-1#Effect 2: aliasing|Effect 2: aliasing]]
   - [[control-theory/81-digital-control-1#Effect 3: quantisation|Effect 3: quantisation]]
   - [[control-theory/81-digital-control-1#Choosing the sample rate|Choosing the sample rate]]
   - [[control-theory/81-digital-control-1#Too slow, too fast, and jitter|Too slow, too fast, and jitter]]
   - [[control-theory/81-digital-control-1#The z-transform|The z-transform]]
   - [[control-theory/81-digital-control-1#Discrete stability|Discrete stability]]
   - [[control-theory/81-digital-control-1#The discrete stability test|The discrete stability test]]
   - [[control-theory/81-digital-control-1#Worked example 1: where do the poles land?|Worked examples]] (8): start at the first and work through all 8
   - [[control-theory/81-digital-control-1#Runnable check: pole maps and one alias|Runnable check: pole maps and one alias]]

## About this page

The details come from the University of Lagos Department of Systems Engineering student handbook for the B.Eng. Systems Engineering programme (2024–2026), which follows the CCMAS curriculum. Where one line of the course content named several topics, they are split or grouped so each line stands alone, and the topics are listed in the order you learn them. A topic whose lesson isn't written yet opens its Coming soon page.

Back to [[unilag-ccmas-systems-engineering/index|all courses]].
