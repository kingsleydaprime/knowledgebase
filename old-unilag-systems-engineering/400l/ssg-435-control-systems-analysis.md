---
id: ae698d47-d57b-404c-8d6b-9424e2f651be
kind: guide
---

# SSG 435: Control Systems Analysis

**This page is the contents of SSG 435: every topic in the course outline, the lessons that teach it, and every part of each lesson you read.**

- **Level:** 400 Level, first semester
- **Units:** 2
- **Status:** Elective (Engineering Analysis, Mechanics and Control; Artificial Intelligence and Mechatronics)

## Topics

Read the topics in order. Under each topic is every part you read, in the order the lessons teach it, and each one links straight to it. Where a line says *worked examples*, start at the first one and work through them all.

1. **[[control-theory/03-modelling-1|Modelling physical systems]]**
   - Taught together with Roots in the s-plane: [[control-theory/03-modelling-1|read the same lesson]]
2. **[[control-theory/03-modelling-1|Roots in the s-plane]]**
   - [[control-theory/03-modelling-1#What a model is|What a model is]]
   - [[control-theory/03-modelling-1#The same equation in different clothes|The same equation in different clothes]]
   - [[control-theory/03-modelling-1#Why Laplace|Why Laplace]]
   - [[control-theory/03-modelling-1#The transforms worth knowing|The transforms worth knowing]]
   - [[control-theory/03-modelling-1#The transfer function of the car|The transfer function of the car]]
   - [[control-theory/03-modelling-1#What poles mean|What poles mean]]
   - [[control-theory/03-modelling-1#The five kinds of pole|The five kinds of pole]]
   - [[control-theory/03-modelling-1#Poles: the stability rule|Poles: the stability rule]]
   - [[control-theory/03-modelling-1#What zeros mean|What zeros mean]]
   - [[control-theory/03-modelling-1#Right-half-plane zeros in real life|Right-half-plane zeros in real life]]
   - [[control-theory/03-modelling-1#Worked example 1: a tank, from balance to poles|Worked examples]] (4): start at the first and work through all 4
3. **[[control-theory/04-modelling-2|Electrical systems]]**
   - [[control-theory/04-modelling-2#What this lesson covers|What this lesson covers]]
   - [[control-theory/04-modelling-2#Impedances|Impedances]]
   - [[control-theory/04-modelling-2#The RLC circuit|The RLC circuit]]
   - [[control-theory/04-modelling-2#Mesh analysis: two loops|Mesh analysis: two loops]]
   - [[control-theory/04-modelling-2#Mesh analysis: Cramer's rule|Mesh analysis: Cramer's rule]]
   - [[control-theory/04-modelling-2#Op-amps|Op-amps]]
   - [[control-theory/04-modelling-2#Loading: why stages don't just multiply|Loading: why stages don't just multiply]]
   - [[control-theory/04-modelling-2#Worked example 1: output across the resistor — a high-pass in disguise|Worked examples]] (8): start at the first and work through all 8
4. **[[control-theory/05-modelling-3|Mechanical systems]]**
   - [[control-theory/05-modelling-3#What this lesson covers|What this lesson covers]]
   - [[control-theory/05-modelling-3#The three elements|The three elements]]
   - [[control-theory/05-modelling-3#Springs together|Springs together]]
   - [[control-theory/05-modelling-3#The method: one equation per displacement|The method: one equation per displacement]]
   - [[control-theory/05-modelling-3#A two-mass system|A two-mass system]]
   - [[control-theory/05-modelling-3#The two-mass system with numbers|The two-mass system with numbers]]
   - [[control-theory/05-modelling-3#The force-voltage analogy|The force-voltage analogy]]
   - [[control-theory/05-modelling-3#From the equations to state space|From the equations to state space]]
   - [[control-theory/05-modelling-3#Worked example 1: one mass, spring and damper, with numbers|Worked examples]] (6): start at the first and work through all 6
5. **[[control-theory/06-modelling-4|Transfer functions of mechanical, electrical and electromechanical components]]**
   - [[control-theory/06-modelling-4#What this lesson covers|What this lesson covers]]
   - [[control-theory/06-modelling-4#The rotational elements|The rotational elements]]
   - [[control-theory/06-modelling-4#A two-inertia system|A two-inertia system]]
   - [[control-theory/06-modelling-4#Gears|Gears]]
   - [[control-theory/06-modelling-4#Reflecting through gears|Reflecting through gears]]
   - [[control-theory/06-modelling-4#The DC motor's equations|The DC motor's equations]]
   - [[control-theory/06-modelling-4#The motor's constants from its curve|The motor's constants from its curve]]
   - [[control-theory/06-modelling-4#Putting it together|Putting it together]]
   - [[control-theory/06-modelling-4#The geared motor as a block diagram|The geared motor as a block diagram]]
   - [[control-theory/06-modelling-4#Worked example 1: a two-inertia system whose angle never settles|Worked examples]] (8): start at the first and work through all 8
6. **[[control-theory/08-modelling-6|Thermal systems]]**
   - [[control-theory/08-modelling-6#What this lesson covers|What this lesson covers]]
   - [[control-theory/08-modelling-6#One lag, three domains|One lag, three domains]]
   - [[control-theory/08-modelling-6#One lag, three domains: the mapping|One lag, three domains: the mapping]]
   - [[control-theory/08-modelling-6#Thermal systems: the energy balance|Thermal systems: the energy balance]]
   - [[control-theory/08-modelling-6#Worked example 1: a heated block warming up|Worked examples]] (4): start at the first and work through all 4
7. **[[control-theory/08-modelling-6|Fluid flow systems]]**
   - [[control-theory/08-modelling-6#Fluid systems: the volume balance|Fluid systems: the volume balance]]
   - [[control-theory/08-modelling-6#Worked example 3: a tank with a linear outlet|Worked examples]] (4): start at the first and work through all 4
   - [[control-theory/08-modelling-6#Runnable check: simulate both balances|Runnable check: simulate both balances]]
8. **[[control-theory/09-block-diagrams-1|Block diagrams]]**
   - [[control-theory/09-block-diagrams-1#What a block diagram is|What a block diagram is]]
   - [[control-theory/09-block-diagrams-1#The elements of a block diagram|The elements of a block diagram]]
   - [[control-theory/09-block-diagrams-1#Series and parallel|Series and parallel]]
   - [[control-theory/09-block-diagrams-1#The feedback rule|The feedback rule]]
9. **[[control-theory/09-block-diagrams-1|Characteristic equations]]**
   - [[control-theory/09-block-diagrams-1#The loop gain and the characteristic equation|The loop gain and the characteristic equation]]
   - [[control-theory/09-block-diagrams-1#The cruise control as a loop|The cruise control as a loop]]
   - [[control-theory/09-block-diagrams-1#Worked example 1: series multiplies, parallel adds — with a subtraction|Worked examples]] (6): start at the first and work through all 6
10. **[[control-theory/12-signal-flow-graphs-1|Signal flow graphs]]**
   - [[control-theory/12-signal-flow-graphs-1#What a signal flow graph is|What a signal flow graph is]]
   - [[control-theory/12-signal-flow-graphs-1#From equations to a graph|From equations to a graph]]
   - [[control-theory/12-signal-flow-graphs-1#Worked example 1: equations become a graph|Worked examples]] (2): start at the first and work through all 2
   - [[control-theory/12-signal-flow-graphs-1#From a block diagram to a graph|From a block diagram to a graph]]
   - [[control-theory/12-signal-flow-graphs-1#Converting the overlapping-loop diagram|Converting the overlapping-loop diagram]]
   - [[control-theory/12-signal-flow-graphs-1#Its paths and loops|Its paths and loops]]
   - [[control-theory/12-signal-flow-graphs-1#Worked example 2: a block diagram becomes a graph|Worked examples]] (4): start at the first and work through all 4
11. **[[control-theory/14-time-response-1|Performance criteria]]**
   - [[control-theory/14-time-response-1#What time response is|What time response is]]
   - [[control-theory/14-time-response-1#First-order systems|First-order systems]]
   - [[control-theory/14-time-response-1#The car's first-order response|The car's first-order response]]
   - [[control-theory/14-time-response-1#Worked example 1: a first-order step, with fresh numbers|Worked examples]] (2): start at the first and work through all 2
   - [[control-theory/14-time-response-1#Forced and natural response|Forced and natural response]]
   - [[control-theory/14-time-response-1#Worked example 2: forced and natural parts, split by hand|Worked examples]] (2): start at the first and work through all 2
   - [[control-theory/14-time-response-1#Reading a first-order step response|Reading a first-order step response]]
   - [[control-theory/14-time-response-1#Worked example 3: reading a model off a first-order plot|Worked examples]] (2): start at the first and work through all 2
   - [[control-theory/14-time-response-1#Second-order systems: the two numbers|Second-order systems: the two numbers]]
   - [[control-theory/14-time-response-1#Second-order systems: the four shapes|Second-order systems: the four shapes]]
   - [[control-theory/14-time-response-1#Reading the poles|Reading the poles]]
   - [[control-theory/14-time-response-1#What each distance means|What each distance means]]
   - [[control-theory/14-time-response-1#Step response specifications|Step response specifications]]
   - [[control-theory/14-time-response-1#The suspension, worked|The suspension, worked]]
   - [[control-theory/14-time-response-1#Two results that shape design|Two results that shape design]]
   - [[control-theory/14-time-response-1#Worked example 4: second-order specifications, worked|Worked examples]] (4): start at the first and work through all 4
12. **[[control-theory/16-stability-1|Stability]]**
   - [[control-theory/16-stability-1#What stability means|What stability means]]
   - [[control-theory/16-stability-1#The three cases|The three cases]]
   - [[control-theory/16-stability-1#Routh–Hurwitz: the free check first|Routh–Hurwitz: the free check first]]
   - [[control-theory/16-stability-1#Worked example 1: the free check, and where it stops|Worked examples]] (2): start at the first and work through all 2
   - [[control-theory/16-stability-1#The Routh array|The Routh array]]
   - [[control-theory/16-stability-1#Worked example 2: counting right-half-plane roots on a cubic|Worked examples]] (2): start at the first and work through all 2
   - [[control-theory/16-stability-1#Routh with the gain left in|Routh with the gain left in]]
   - [[control-theory/16-stability-1#The stable range and the ultimate gain|The stable range and the ultimate gain]]
   - [[control-theory/16-stability-1#Worked example 3: a stable gain range, with fresh numbers|Worked examples]] (2): start at the first and work through all 2
   - [[control-theory/16-stability-1#Stability isn't yes or no|Stability isn't yes or no]]
   - [[control-theory/16-stability-1#Runnable check: the first column as K grows|Runnable check: the first column as K grows]]
   - [[control-theory/16-stability-1#Worked example 4: reading a first column's signs (the counting slip)|Worked examples]] (2): start at the first and work through all 2
13. **[[control-theory/23-root-locus-1|Root locus]]**
   - [[control-theory/23-root-locus-1#What the root locus is|What the root locus is]]
   - [[control-theory/23-root-locus-1#The six rules: where branches go|The six rules: where branches go]]
   - [[control-theory/23-root-locus-1#The six rules: special points|The six rules: special points]]
   - [[control-theory/23-root-locus-1#Drawing our loop's locus|Drawing our loop's locus]]
   - [[control-theory/23-root-locus-1#Drawing the locus: real-axis segments|Drawing the locus: real-axis segments]]
   - [[control-theory/23-root-locus-1#Drawing the locus: asymptotes|Drawing the locus: asymptotes]]
   - [[control-theory/23-root-locus-1#Drawing the locus: the breakaway point|Drawing the locus: the breakaway point]]
   - [[control-theory/23-root-locus-1#Drawing the locus: crossing the imaginary axis|Drawing the locus: crossing the imaginary axis]]
   - [[control-theory/23-root-locus-1#Drawing the locus: joining it up|Drawing the locus: joining it up]]
   - [[control-theory/23-root-locus-1#Reading a locus|Reading a locus]]
   - [[control-theory/23-root-locus-1#Pole–zero cancellation: a warning|Pole–zero cancellation: a warning]]
   - [[control-theory/23-root-locus-1#Worked example 1: sketching a fresh locus by the six rules|Worked examples]] (8): start at the first and work through all 8
   - [[control-theory/23-root-locus-1#Runnable check: breakaway and angles in numbers|Runnable check: breakaway and angles in numbers]]
14. **[[control-theory/26-frequency-response-1|Bode plots]]**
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
15. **[[control-theory/29-nyquist-1|Nyquist diagrams]]**
   - [[control-theory/29-nyquist-1#What the Nyquist plot is|What the Nyquist plot is]]
   - [[control-theory/29-nyquist-1#Why the point −1|Why the point −1]]
   - [[control-theory/29-nyquist-1#The criterion|The criterion]]
   - [[control-theory/29-nyquist-1#The two cases in practice|The two cases in practice]]
   - [[control-theory/29-nyquist-1#Our loop on a Nyquist plot|Our loop on a Nyquist plot]]
   - [[control-theory/29-nyquist-1#Reading margins off the plot|Reading margins off the plot]]
   - [[control-theory/29-nyquist-1#Margins can lie|Margins can lie]]
   - [[control-theory/29-nyquist-1#What a good $M_s$ guarantees|What a good $M_s$ guarantees]]
   - [[control-theory/29-nyquist-1#Worked example 1: counting encirclements on a fresh contour|Worked examples]] (6): start at the first and work through all 6
   - [[control-theory/29-nyquist-1#Runnable check: count the wraps by winding|Runnable check: count the wraps by winding]]
16. **[[control-theory/30-nyquist-2|Polar plots]]**
   - [[control-theory/30-nyquist-2#What sketching a polar plot is|What sketching a polar plot is]]
   - [[control-theory/30-nyquist-2#The basic shapes|The basic shapes]]
   - [[control-theory/30-nyquist-2#The sketching procedure|The sketching procedure]]
   - [[control-theory/30-nyquist-2#Worked: a type-0 third-order loop|Worked: a type-0 third-order loop]]
   - [[control-theory/30-nyquist-2#The type-0 loop's plot and verdict|The type-0 loop's plot and verdict]]
   - [[control-theory/30-nyquist-2#Poles at the origin: closing the contour|Poles at the origin: closing the contour]]
   - [[control-theory/30-nyquist-2#Worked: our type-1 loop sketched|Worked examples]] (7): start at the first and work through all 7
   - [[control-theory/30-nyquist-2#Runnable check: the sketch points themselves|Runnable check: the sketch points themselves]]
17. **[[control-theory/32-inverse-nyquist-plots|Inverse Nyquist plots]]**
   - [[control-theory/32-inverse-nyquist-plots#What the inverse Nyquist plot is|What the inverse Nyquist plot is]]
   - [[control-theory/32-inverse-nyquist-plots#The mapping, in rules|The mapping, in rules]]
   - [[control-theory/32-inverse-nyquist-plots#Reading the margins off the inverse plot|Reading the margins off the inverse plot]]
   - [[control-theory/32-inverse-nyquist-plots#Counting encirclements on the inverse plot|Counting encirclements on the inverse plot]]
   - [[control-theory/32-inverse-nyquist-plots#The sensitivity circle, inverted|The sensitivity circle, inverted]]
   - [[control-theory/32-inverse-nyquist-plots#Worked example 1: reading both margins from the inverse plot|Worked examples]] (8): start at the first and work through all 8
   - [[control-theory/32-inverse-nyquist-plots#Runnable check: winding numbers on the contour|Runnable check: winding numbers on the contour]]
18. **[[control-theory/33-state-space-1|State-space description of control systems]]**
   - [[control-theory/33-state-space-1#What state space is|What state space is]]
   - [[control-theory/33-state-space-1#What "state" really means|What "state" really means]]
   - [[control-theory/33-state-space-1#The suspension in state space|The suspension in state space]]
   - [[control-theory/33-state-space-1#Watching the state move|Watching the state move]]
   - [[control-theory/33-state-space-1#Many coordinate choices, one system|Many coordinate choices, one system]]
   - [[control-theory/33-state-space-1#Why bother|Why bother]]
   - [[control-theory/33-state-space-1#Many inputs and outputs|Many inputs and outputs]]
   - [[control-theory/33-state-space-1#Worked example 1: a fresh mass, spring and damper in matrices|Worked examples]] (6): start at the first and work through all 6
   - [[control-theory/33-state-space-1#Runnable check: step the state equation|Runnable check: step the state equation]]
19. **[[control-theory/37-analogue-computer-simulation|Analogue computer simulation of control systems]]**
   - [[control-theory/37-analogue-computer-simulation#What analogue computer simulation is|What analogue computer simulation is]]
   - [[control-theory/37-analogue-computer-simulation#The three building blocks|The three building blocks]]
   - [[control-theory/37-analogue-computer-simulation#Worked example 1: patching a first-order equation|Worked examples]] (8): start at the first and work through all 8
   - [[control-theory/37-analogue-computer-simulation#Runnable check: simulating the patch in Python|Runnable check: simulating the patch in Python]]

## About this page

The details come from the old UNILAG B.Sc. Systems Engineering curriculum. Where one line of the outline named several topics, each one is listed on its own. The topics are listed in the order you learn them, which is not always the order of the official outline. A topic whose lesson isn't written yet opens its Coming soon page. A topic marked *coming soon* gets its parts listed once its lesson is written.

Back to [[old-unilag-systems-engineering/index|all courses]].
