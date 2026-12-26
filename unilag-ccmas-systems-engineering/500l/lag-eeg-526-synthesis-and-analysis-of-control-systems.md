---
id: eed6af4d-5a72-48ae-9abe-8694b55b3ab4
kind: guide
---

# LAG-EEG 526: Synthesis and Analysis of Control Systems

**This page is the contents of LAG-EEG 526: every topic in the course content, the lessons that teach it, and every part of each lesson you read.**

- **Level:** 500 Level, second semester
- **Units:** 2
- **Status:** Elective
- **Option:** Option 4: Electronics and Control Systems

## Topics

Read the topics in order. Under each topic is every part you read, in the order the lessons teach it, and each one links straight to it. Where a line says *worked examples*, start at the first one and work through them all.

1. **[[control-theory/32-pid-control-1|PID control and three-term controllers]]**
   - [[control-theory/32-pid-control-1#What PID control is|What PID control is]]
   - [[control-theory/32-pid-control-1#Worked example 1: the three terms at one instant|Worked examples]] (2)
   - [[control-theory/32-pid-control-1#Proportional|Proportional]]
   - [[control-theory/32-pid-control-1#Worked example 2: proportional offset: smaller, never zero|Worked examples]] (2)
   - [[control-theory/32-pid-control-1#Integral|Integral]]
   - [[control-theory/32-pid-control-1#Integral windup: the classic bug|Integral windup: the classic bug]]
   - [[control-theory/32-pid-control-1#Worked example 3: windup counted in units, before it is seen|Worked examples]] (2)
   - [[control-theory/32-pid-control-1#Windup in the car|Windup in the car]]
   - [[control-theory/32-pid-control-1#Three fixes for windup|Three fixes for windup]]
2. **[[control-theory/117-compensator-design|Lead, lag, lead-lag and lag-lead compensators]]**
   - [[control-theory/117-compensator-design#What a compensator is|What a compensator is]]
   - [[control-theory/117-compensator-design#One formula for both|One formula for both]]
   - [[control-theory/117-compensator-design#The top of the hill|The top of the hill]]
   - [[control-theory/117-compensator-design#Worked example 1: how much lead is in it?|Worked example 1: how much lead is in it?]]
   - [[control-theory/117-compensator-design#The solar panel, with gain alone|The solar panel, with gain alone]]
   - [[control-theory/117-compensator-design#Lead design on one page|Lead design on one page]]
   - [[control-theory/117-compensator-design#Worked example 2: a lead for the solar panel|Worked example 2: a lead for the solar panel]]
   - [[control-theory/117-compensator-design#Did the lead work?|Did the lead work?]]
   - [[control-theory/117-compensator-design#Lag design on one page|Lag design on one page]]
   - [[control-theory/117-compensator-design#Worked example 3: a lag for the solar panel|Worked example 3: a lag for the solar panel]]
   - [[control-theory/117-compensator-design#Same margin, different life|Same margin, different life]]
   - [[control-theory/117-compensator-design#Worked example 4: a lag and a lead together|Worked example 4: a lag and a lead together]]
   - [[control-theory/117-compensator-design#Lag-lead or lead-lag?|Lag-lead or lead-lag?]]
3. **[[control-theory/40-root-locus-design-1|Designing compensators with root locus]]**
   - [[control-theory/40-root-locus-design-1#What design by root locus is|What design by root locus is]]
   - [[control-theory/40-root-locus-design-1#What adding poles and zeros does|What adding poles and zeros does]]
   - [[control-theory/40-root-locus-design-1#The lead compensator|The lead compensator]]
   - [[control-theory/40-root-locus-design-1#Lead design worked: the setup|Lead design worked: the setup]]
   - [[control-theory/40-root-locus-design-1#Lead design worked: the angles|Lead design worked: the angles]]
   - [[control-theory/40-root-locus-design-1#The bisector method|The bisector method]]
   - [[control-theory/40-root-locus-design-1#The lag compensator|The lag compensator]]
   - [[control-theory/40-root-locus-design-1#Lag design worked|Lag design worked]]
4. **[[control-theory/43-frequency-response-1|Designing compensators with Bode plots]]**
   - [[control-theory/43-frequency-response-1#What frequency response is|What frequency response is]]
   - [[control-theory/43-frequency-response-1#Why engineers love it|Why engineers love it]]
   - [[control-theory/43-frequency-response-1#Bode plots and decibels|Bode plots and decibels]]
   - [[control-theory/43-frequency-response-1#The building blocks|The building blocks]]
   - [[control-theory/43-frequency-response-1#One pole in detail|One pole in detail]]
   - [[control-theory/43-frequency-response-1#Sketching by hand|Sketching by hand]]
   - [[control-theory/43-frequency-response-1#Sketching our loop|Sketching our loop]]
   - [[control-theory/43-frequency-response-1#Our loop's Bode plot|Our loop's Bode plot]]
   - [[control-theory/43-frequency-response-1#Second-order resonance|Second-order resonance]]
   - [[control-theory/43-frequency-response-1#Why resonance is dangerous|Why resonance is dangerous]]
5. **[[control-theory/56-state-space-1|State-space models and solving the state equations]]**
   - [[control-theory/56-state-space-1#What state space is|What state space is]]
   - [[control-theory/56-state-space-1#What "state" really means|What "state" really means]]
   - [[control-theory/56-state-space-1#The suspension in state space|The suspension in state space]]
   - [[control-theory/56-state-space-1#Watching the state move|Watching the state move]]
   - [[control-theory/56-state-space-1#Many coordinate choices, one system|Many coordinate choices, one system]]
   - [[control-theory/56-state-space-1#Why bother|Why bother]]
   - [[control-theory/56-state-space-1#Many inputs and outputs|Many inputs and outputs]]
   - [[control-theory/56-state-space-1#Worked example 1: a fresh mass, spring and damper in matrices|Worked examples]] (6)
   - [[control-theory/56-state-space-1#Runnable check: step the state equation|Runnable check: step the state equation]]
6. **[[control-theory/62-controllability-and-observability-1|Controllability and observability]]**
   - [[control-theory/62-controllability-and-observability-1#What controllability and observability are|What controllability and observability are]]
   - [[control-theory/62-controllability-and-observability-1#The controllability test|The controllability test]]
   - [[control-theory/62-controllability-and-observability-1#Controllability on the suspension|Controllability on the suspension]]
   - [[control-theory/62-controllability-and-observability-1#When controllability fails|When controllability fails]]
   - [[control-theory/62-controllability-and-observability-1#A test that tells you how controllable|A test that tells you how controllable]]
   - [[control-theory/62-controllability-and-observability-1#Observability|Observability]]
   - [[control-theory/62-controllability-and-observability-1#Observability on the car|Observability on the car]]
   - [[control-theory/62-controllability-and-observability-1#Duality|Duality]]
   - [[control-theory/62-controllability-and-observability-1#Minimal realisation|Minimal realisation]]
7. **[[control-theory/64-pole-placement-1|Pole placement by state feedback]]**
   - [[control-theory/64-pole-placement-1#What pole placement is|What pole placement is]]
   - [[control-theory/64-pole-placement-1#Placing the suspension's poles|Placing the suspension's poles]]
   - [[control-theory/64-pole-placement-1#The gains, and what they mean|The gains, and what they mean]]
   - [[control-theory/64-pole-placement-1#Passive against placed poles|Passive against placed poles]]
   - [[control-theory/64-pole-placement-1#Computing K in general|Computing K in general]]
   - [[control-theory/64-pole-placement-1#Choosing where to put them|Choosing where to put them]]
   - [[control-theory/64-pole-placement-1#Three warnings|Three warnings]]
   - [[control-theory/64-pole-placement-1#Integral action|Integral action]]
   - [[control-theory/64-pole-placement-1#The catch: you need every state|The catch: you need every state]]
8. **[[control-theory/66-observers-1|Observers and observer-based state feedback]]**
   - [[control-theory/66-observers-1#What an observer is|What an observer is]]
   - [[control-theory/66-observers-1#Why just simulating fails|Why just simulating fails]]
   - [[control-theory/66-observers-1#The Luenberger observer|The Luenberger observer]]
   - [[control-theory/66-observers-1#Error dynamics|Error dynamics]]
   - [[control-theory/66-observers-1#An observer for the suspension|An observer for the suspension]]
   - [[control-theory/66-observers-1#Watching the observer catch up|Watching the observer catch up]]
   - [[control-theory/66-observers-1#The separation principle|The separation principle]]
   - [[control-theory/66-observers-1#The two limits of separation|The two limits of separation]]
9. **[[control-theory/74-optimal-control-5|Optimal control, state regulators and the differential Riccati equation]]**
   - [[control-theory/74-optimal-control-5#What the Riccati equation does|What the Riccati equation does]]
   - [[control-theory/74-optimal-control-5#The sweep: guess the costate|The sweep: guess the costate]]
   - [[control-theory/74-optimal-control-5#The cost-to-go|The cost-to-go]]
   - [[control-theory/74-optimal-control-5#The worked problem: the setup|The worked problem: the setup]]
   - [[control-theory/74-optimal-control-5#The worked problem: the backward sweep|The worked problem: the backward sweep]]
   - [[control-theory/74-optimal-control-5#The worked problem: running it forwards|The worked problem: running it forwards]]
   - [[control-theory/74-optimal-control-5#The steady state, and a surprise|The steady state, and a surprise]]
   - [[control-theory/74-optimal-control-5#Pricing a fixed gain: the Lyapunov equation|Pricing a fixed gain: the Lyapunov equation]]
10. **[[control-theory/99-lyapunov-stability-1|Lyapunov stability and the direct method]]**
   - [[control-theory/99-lyapunov-stability-1#What stable means|What stable means]]
   - [[control-theory/99-lyapunov-stability-1#Why we need a careful definition|Why we need a careful definition]]
   - [[control-theory/99-lyapunov-stability-1#The definitions|The definitions]]
   - [[control-theory/99-lyapunov-stability-1#Asymptotic, marginal and unstable|Asymptotic, marginal and unstable]]
   - [[control-theory/99-lyapunov-stability-1#Converging isn't enough|Converging isn't enough]]
   - [[control-theory/99-lyapunov-stability-1#Linear systems|Linear systems]]
   - [[control-theory/99-lyapunov-stability-1#The Jordan-block catch|The Jordan-block catch]]
   - [[control-theory/99-lyapunov-stability-1#Linear time-varying systems|Linear time-varying systems]]
11. **[[control-theory/82-digital-control-1|Digital simulation and discrete design with z-transforms]]**
   - [[control-theory/82-digital-control-1#What digital control is|What digital control is]]
   - [[control-theory/82-digital-control-1#Effect 1: the hold adds delay|Effect 1: the hold adds delay]]
   - [[control-theory/82-digital-control-1#Effect 2: aliasing|Effect 2: aliasing]]
   - [[control-theory/82-digital-control-1#Effect 3: quantisation|Effect 3: quantisation]]
   - [[control-theory/82-digital-control-1#Choosing the sample rate|Choosing the sample rate]]
   - [[control-theory/82-digital-control-1#Too slow, too fast, and jitter|Too slow, too fast, and jitter]]
   - [[control-theory/82-digital-control-1#The z-transform|The z-transform]]
   - [[control-theory/82-digital-control-1#Discrete stability|Discrete stability]]
   - [[control-theory/82-digital-control-1#The discrete stability test|The discrete stability test]]
12. **[[control-theory/86-nonlinear-systems|Non-linearities in control systems]]**
   - [[control-theory/86-nonlinear-systems#What a nonlinear system is|What a nonlinear system is]]
   - [[control-theory/86-nonlinear-systems#Hard nonlinearities|Hard nonlinearities]]
   - [[control-theory/86-nonlinear-systems#Equilibrium points|Equilibrium points]]
   - [[control-theory/86-nonlinear-systems#Behaviours with no linear equivalent|Behaviours with no linear equivalent]]
   - [[control-theory/86-nonlinear-systems#Stability becomes local|Stability becomes local]]
   - [[control-theory/86-nonlinear-systems#Worked example 1: three equilibria, classified|Worked examples]] (6)
   - [[control-theory/86-nonlinear-systems#Runnable check: classify the three equilibria|Runnable check: classify the three equilibria]]

## Whole papers and mock exams

For timed practice, sit a whole paper closed-book, then mark it with the worked answers.

- [[unilag-ccmas-systems-engineering/500l/lag-eeg-526-mock-exam-1|Mock Exam 1: a drone, a robot that balances, and a digital filter]]
- [[unilag-ccmas-systems-engineering/500l/lag-eeg-526-mock-exam-2|Mock Exam 2: a telescope, a lift, and a relay that hums]]
- [[unilag-ccmas-systems-engineering/500l/lag-eeg-526-mock-exam-3|Mock Exam 3: a cart on ice, an electric wheelchair, and a rolling ship]]

## About this page

The details come from the University of Lagos Department of Systems Engineering student handbook for the B.Eng. Systems Engineering programme (2024–2026), which follows the CCMAS curriculum. Where one line of the course content named several topics, they are split or grouped so each line stands alone, and the topics are listed in the order you learn them. A topic whose lesson isn't written yet opens its Coming soon page.

Back to [[unilag-ccmas-systems-engineering/index|all courses]].
