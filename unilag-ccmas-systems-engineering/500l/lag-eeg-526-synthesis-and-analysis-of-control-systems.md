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

1. **[[control-theory/21-pid-control-1|PID control and three-term controllers]]**
   - [[control-theory/21-pid-control-1#What PID control is|What PID control is]]
   - [[control-theory/21-pid-control-1#Worked example 1: the three terms at one instant|Worked examples]] (2): start at the first and work through all 2
   - [[control-theory/21-pid-control-1#Proportional|Proportional]]
   - [[control-theory/21-pid-control-1#Worked example 2: proportional offset: smaller, never zero|Worked examples]] (2): start at the first and work through all 2
   - [[control-theory/21-pid-control-1#Integral|Integral]]
   - [[control-theory/21-pid-control-1#Integral windup: the classic bug|Integral windup: the classic bug]]
   - [[control-theory/21-pid-control-1#Worked example 3: windup counted in units, before it is seen|Worked examples]] (2): start at the first and work through all 2
   - [[control-theory/21-pid-control-1#Windup in the car|Windup in the car]]
   - [[control-theory/21-pid-control-1#Three fixes for windup|Three fixes for windup]]
   - [[control-theory/21-pid-control-1#Derivative|Derivative]]
   - [[control-theory/21-pid-control-1#Worked example 4: what a filtered derivative does to signal and noise|Worked examples]] (2): start at the first and work through all 2
   - [[control-theory/21-pid-control-1#Derivative: kick and dead time|Derivative: kick and dead time]]
   - [[control-theory/21-pid-control-1#Worked example 5: derivative kick, counted|Worked examples]] (2): start at the first and work through all 2
2. **[[control-theory/67-compensator-design|Lead, lag, lead-lag and lag-lead compensators]]**
3. **[[control-theory/25-root-locus-design|Designing compensators with root locus]]**
   - [[control-theory/25-root-locus-design#What design by root locus is|What design by root locus is]]
   - [[control-theory/25-root-locus-design#What adding poles and zeros does|What adding poles and zeros does]]
   - [[control-theory/25-root-locus-design#The lead compensator|The lead compensator]]
   - [[control-theory/25-root-locus-design#Lead design worked: the setup|Lead design worked: the setup]]
   - [[control-theory/25-root-locus-design#Lead design worked: the angles|Lead design worked: the angles]]
   - [[control-theory/25-root-locus-design#The bisector method|The bisector method]]
   - [[control-theory/25-root-locus-design#The lag compensator|The lag compensator]]
   - [[control-theory/25-root-locus-design#Lag design worked|Lag design worked]]
   - [[control-theory/25-root-locus-design#Worked example 1: a lead design from an angle deficiency|Worked examples]] (6): start at the first and work through all 6
   - [[control-theory/25-root-locus-design#Runnable check: deficiency and lag ratio|Runnable check: deficiency and lag ratio]]
4. **[[control-theory/26-frequency-response-1|Designing compensators with Bode plots]]**
   - [[control-theory/26-frequency-response-1#What frequency response is|What frequency response is]]
   - [[control-theory/26-frequency-response-1#Why engineers love it|Why engineers love it]]
   - [[control-theory/26-frequency-response-1#Bode plots and decibels|Bode plots and decibels]]
   - [[control-theory/26-frequency-response-1#The building blocks|The building blocks]]
   - [[control-theory/26-frequency-response-1#One pole in detail|One pole in detail]]
   - [[control-theory/26-frequency-response-1#Sketching by hand|Sketching by hand]]
   - [[control-theory/26-frequency-response-1#Sketching our loop|Sketching our loop]]
   - [[control-theory/26-frequency-response-1#Our loop's Bode plot|Our loop's Bode plot]]
   - [[control-theory/26-frequency-response-1#Second-order resonance|Second-order resonance]]
   - [[control-theory/26-frequency-response-1#Why resonance is dangerous|Why resonance is dangerous]]
   - [[control-theory/26-frequency-response-1#Worked example 1: gain and phase at chosen frequencies|Worked examples]] (8): start at the first and work through all 8
   - [[control-theory/26-frequency-response-1#Runnable check: evaluate a Bode point anywhere|Runnable check: evaluate a Bode point anywhere]]
5. **[[control-theory/33-state-space-1|State-space models and solving the state equations]]**
   - [[control-theory/33-state-space-1#What state space is|What state space is]]
   - [[control-theory/33-state-space-1#What "state" really means|What "state" really means]]
   - [[control-theory/33-state-space-1#The suspension in state space|The suspension in state space]]
   - [[control-theory/33-state-space-1#Watching the state move|Watching the state move]]
   - [[control-theory/33-state-space-1#Many coordinate choices, one system|Many coordinate choices, one system]]
   - [[control-theory/33-state-space-1#Why bother|Why bother]]
   - [[control-theory/33-state-space-1#Many inputs and outputs|Many inputs and outputs]]
   - [[control-theory/33-state-space-1#Worked example 1: a fresh mass, spring and damper in matrices|Worked examples]] (6): start at the first and work through all 6
   - [[control-theory/33-state-space-1#Runnable check: step the state equation|Runnable check: step the state equation]]
6. **[[control-theory/38-controllability-and-observability|Controllability and observability]]**
   - [[control-theory/38-controllability-and-observability#What controllability and observability are|What controllability and observability are]]
   - [[control-theory/38-controllability-and-observability#The controllability test|The controllability test]]
   - [[control-theory/38-controllability-and-observability#Controllability on the suspension|Controllability on the suspension]]
   - [[control-theory/38-controllability-and-observability#When controllability fails|When controllability fails]]
   - [[control-theory/38-controllability-and-observability#A test that tells you how controllable|A test that tells you how controllable]]
   - [[control-theory/38-controllability-and-observability#Observability|Observability]]
   - [[control-theory/38-controllability-and-observability#Observability on the car|Observability on the car]]
   - [[control-theory/38-controllability-and-observability#Duality|Duality]]
   - [[control-theory/38-controllability-and-observability#Minimal realisation|Minimal realisation]]
   - [[control-theory/38-controllability-and-observability#Worked example 1: controllability of a companion system|Worked examples]] (8): start at the first and work through all 8
7. **[[control-theory/39-pole-placement|Pole placement by state feedback]]**
   - [[control-theory/39-pole-placement#What pole placement is|What pole placement is]]
   - [[control-theory/39-pole-placement#Placing the suspension's poles|Placing the suspension's poles]]
   - [[control-theory/39-pole-placement#The gains, and what they mean|The gains, and what they mean]]
   - [[control-theory/39-pole-placement#Passive against placed poles|Passive against placed poles]]
   - [[control-theory/39-pole-placement#Computing K in general|Computing K in general]]
   - [[control-theory/39-pole-placement#Choosing where to put them|Choosing where to put them]]
   - [[control-theory/39-pole-placement#Three warnings|Three warnings]]
   - [[control-theory/39-pole-placement#Integral action|Integral action]]
   - [[control-theory/39-pole-placement#The catch: you need every state|The catch: you need every state]]
   - [[control-theory/39-pole-placement#Worked example 1: placing a scalar pole|Worked examples]] (6): start at the first and work through all 6
8. **[[control-theory/40-observers|Observers and observer-based state feedback]]**
   - [[control-theory/40-observers#What an observer is|What an observer is]]
   - [[control-theory/40-observers#Why just simulating fails|Why just simulating fails]]
   - [[control-theory/40-observers#The Luenberger observer|The Luenberger observer]]
   - [[control-theory/40-observers#Error dynamics|Error dynamics]]
   - [[control-theory/40-observers#An observer for the suspension|An observer for the suspension]]
   - [[control-theory/40-observers#Watching the observer catch up|Watching the observer catch up]]
   - [[control-theory/40-observers#The separation principle|The separation principle]]
   - [[control-theory/40-observers#The two limits of separation|The two limits of separation]]
   - [[control-theory/40-observers#Worked example 1: scalar error dynamics with numbers|Worked examples]] (8): start at the first and work through all 8
9. **[[control-theory/44-optimal-control-3|Optimal control, state regulators and the differential Riccati equation]]**
   - [[control-theory/44-optimal-control-3#What the Riccati equation does|What the Riccati equation does]]
   - [[control-theory/44-optimal-control-3#The sweep: guess the costate|The sweep: guess the costate]]
   - [[control-theory/44-optimal-control-3#The cost-to-go|The cost-to-go]]
   - [[control-theory/44-optimal-control-3#The worked problem: the setup|The worked problem: the setup]]
   - [[control-theory/44-optimal-control-3#The worked problem: the backward sweep|The worked problem: the backward sweep]]
   - [[control-theory/44-optimal-control-3#The worked problem: running it forwards|The worked problem: running it forwards]]
   - [[control-theory/44-optimal-control-3#The steady state, and a surprise|The steady state, and a surprise]]
   - [[control-theory/44-optimal-control-3#Pricing a fixed gain: the Lyapunov equation|Pricing a fixed gain: the Lyapunov equation]]
   - [[control-theory/44-optimal-control-3#Worked example 1: one Riccati step on a stable plant|Worked examples]] (8): start at the first and work through all 8
10. **[[control-theory/57-lyapunov-stability-1|Lyapunov stability and the direct method]]**
   - [[control-theory/57-lyapunov-stability-1#Why we need a careful definition|Why we need a careful definition]]
   - [[control-theory/57-lyapunov-stability-1#The definitions|The definitions]]
   - [[control-theory/57-lyapunov-stability-1#Asymptotic, marginal and unstable|Asymptotic, marginal and unstable]]
   - [[control-theory/57-lyapunov-stability-1#Converging isn't enough|Converging isn't enough]]
   - [[control-theory/57-lyapunov-stability-1#Linear systems|Linear systems]]
   - [[control-theory/57-lyapunov-stability-1#The Jordan-block catch|The Jordan-block catch]]
   - [[control-theory/57-lyapunov-stability-1#Linear time-varying systems|Linear time-varying systems]]
   - [[control-theory/57-lyapunov-stability-1#Worked example 1: two decaying modes|Worked examples]] (8): start at the first and work through all 8
11. **[[control-theory/48-digital-control-1|Digital simulation and discrete design with z-transforms]]**
   - [[control-theory/48-digital-control-1#What digital control is|What digital control is]]
   - [[control-theory/48-digital-control-1#Effect 1: the hold adds delay|Effect 1: the hold adds delay]]
   - [[control-theory/48-digital-control-1#Effect 2: aliasing|Effect 2: aliasing]]
   - [[control-theory/48-digital-control-1#Effect 3: quantisation|Effect 3: quantisation]]
   - [[control-theory/48-digital-control-1#Choosing the sample rate|Choosing the sample rate]]
   - [[control-theory/48-digital-control-1#Too slow, too fast, and jitter|Too slow, too fast, and jitter]]
   - [[control-theory/48-digital-control-1#The z-transform|The z-transform]]
   - [[control-theory/48-digital-control-1#Discrete stability|Discrete stability]]
   - [[control-theory/48-digital-control-1#The discrete stability test|The discrete stability test]]
   - [[control-theory/48-digital-control-1#Worked example 1: where do the poles land?|Worked examples]] (8): start at the first and work through all 8
   - [[control-theory/48-digital-control-1#Runnable check: pole maps and one alias|Runnable check: pole maps and one alias]]
12. **[[control-theory/50-nonlinear-systems|Non-linearities in control systems]]**
   - [[control-theory/50-nonlinear-systems#What a nonlinear system is|What a nonlinear system is]]
   - [[control-theory/50-nonlinear-systems#Hard nonlinearities|Hard nonlinearities]]
   - [[control-theory/50-nonlinear-systems#Equilibrium points|Equilibrium points]]
   - [[control-theory/50-nonlinear-systems#Behaviours with no linear equivalent|Behaviours with no linear equivalent]]
   - [[control-theory/50-nonlinear-systems#Stability becomes local|Stability becomes local]]
   - [[control-theory/50-nonlinear-systems#Worked example 1: three equilibria, classified|Worked examples]] (6): start at the first and work through all 6
   - [[control-theory/50-nonlinear-systems#Runnable check: classify the three equilibria|Runnable check: classify the three equilibria]]

## About this page

The details come from the University of Lagos Department of Systems Engineering student handbook for the B.Eng. Systems Engineering programme (2024–2026), which follows the CCMAS curriculum. Where one line of the course content named several topics, they are split or grouped so each line stands alone, and the topics are listed in the order you learn them. A topic whose lesson isn't written yet opens its Coming soon page.

Back to [[unilag-ccmas-systems-engineering/index|all courses]].
