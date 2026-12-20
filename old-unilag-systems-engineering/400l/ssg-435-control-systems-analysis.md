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
   - [[control-theory/03-modelling-1#What a model is|What a model is]]
   - [[control-theory/03-modelling-1#The same equation in different clothes|The same equation in different clothes]]
   - [[control-theory/03-modelling-1#Why Laplace|Why Laplace]]
   - [[control-theory/03-modelling-1#The transforms worth knowing|The transforms worth knowing]]
   - [[control-theory/03-modelling-1#The transfer function of the car|The transfer function of the car]]
2. **[[control-theory/03-modelling-1|Roots in the s-plane]]**
   - Taught together with Modelling physical systems above: [[control-theory/03-modelling-1|read the same lesson]]
3. **[[control-theory/05-modelling-3|Electrical systems]]**
   - [[control-theory/05-modelling-3#What this lesson covers|What this lesson covers]]
   - [[control-theory/05-modelling-3#Impedances|Impedances]]
   - [[control-theory/05-modelling-3#The RLC circuit|The RLC circuit]]
   - [[control-theory/05-modelling-3#Mesh analysis: two loops|Mesh analysis: two loops]]
   - [[control-theory/05-modelling-3#Mesh analysis: Cramer's rule|Mesh analysis: Cramer's rule]]
   - [[control-theory/05-modelling-3#Op-amps|Op-amps]]
   - [[control-theory/05-modelling-3#Loading: why stages don't just multiply|Loading: why stages don't just multiply]]
4. **[[control-theory/07-modelling-5|Mechanical systems]]**
   - [[control-theory/07-modelling-5#What this lesson covers|What this lesson covers]]
   - [[control-theory/07-modelling-5#The three elements|The three elements]]
   - [[control-theory/07-modelling-5#Springs together|Springs together]]
   - [[control-theory/07-modelling-5#The method: one equation per displacement|The method: one equation per displacement]]
   - [[control-theory/07-modelling-5#A two-mass system|A two-mass system]]
   - [[control-theory/07-modelling-5#The two-mass system with numbers|The two-mass system with numbers]]
   - [[control-theory/07-modelling-5#The force-voltage analogy|The force-voltage analogy]]
   - [[control-theory/07-modelling-5#From the equations to state space|From the equations to state space]]
   - [[control-theory/07-modelling-5#Worked example 1: one mass, spring and damper, with numbers|Worked examples]] (6): start at the first and work through all 6
5. **[[control-theory/08-modelling-6|Transfer functions of mechanical, electrical and electromechanical components]]**
   - [[control-theory/08-modelling-6#What this lesson covers|What this lesson covers]]
   - [[control-theory/08-modelling-6#The rotational elements|The rotational elements]]
   - [[control-theory/08-modelling-6#A two-inertia system|A two-inertia system]]
   - [[control-theory/08-modelling-6#Gears|Gears]]
   - [[control-theory/08-modelling-6#Reflecting through gears|Reflecting through gears]]
   - [[control-theory/08-modelling-6#The DC motor's equations|The DC motor's equations]]
   - [[control-theory/08-modelling-6#The motor's constants from its curve|The motor's constants from its curve]]
   - [[control-theory/08-modelling-6#Putting it together|Putting it together]]
   - [[control-theory/08-modelling-6#The geared motor as a block diagram|The geared motor as a block diagram]]
6. **[[control-theory/11-modelling-9|Thermal systems]]**
   - [[control-theory/11-modelling-9#What this lesson covers|What this lesson covers]]
   - [[control-theory/11-modelling-9#One lag, three domains|One lag, three domains]]
   - [[control-theory/11-modelling-9#One lag, three domains: the mapping|One lag, three domains: the mapping]]
   - [[control-theory/11-modelling-9#Thermal systems: the energy balance|Thermal systems: the energy balance]]
   - [[control-theory/11-modelling-9#Worked example 1: a heated block warming up|Worked examples]] (4): start at the first and work through all 4
7. **[[control-theory/11-modelling-9|Fluid flow systems]]**
   - Taught together with Thermal systems above: the same parts
8. **[[control-theory/13-block-diagrams-1|Block diagrams]]**
   - [[control-theory/13-block-diagrams-1#What a block diagram is|What a block diagram is]]
   - [[control-theory/13-block-diagrams-1#The elements of a block diagram|The elements of a block diagram]]
   - [[control-theory/13-block-diagrams-1#Series and parallel|Series and parallel]]
   - [[control-theory/13-block-diagrams-1#The feedback rule|The feedback rule]]
9. **[[control-theory/13-block-diagrams-1|Characteristic equations]]**
   - [[control-theory/13-block-diagrams-1#The loop gain and the characteristic equation|The loop gain and the characteristic equation]]
   - [[control-theory/13-block-diagrams-1#The cruise control as a loop|The cruise control as a loop]]
   - [[control-theory/13-block-diagrams-1#Worked example 1: series multiplies, parallel adds — with a subtraction|Worked examples]] (6): start at the first and work through all 6
10. **[[control-theory/16-signal-flow-graphs-1|Signal flow graphs]]**
   - [[control-theory/16-signal-flow-graphs-1#What a signal flow graph is|What a signal flow graph is]]
   - [[control-theory/16-signal-flow-graphs-1#From equations to a graph|From equations to a graph]]
   - [[control-theory/16-signal-flow-graphs-1#Worked example 1: equations become a graph|Worked examples]] (2): start at the first and work through all 2
   - [[control-theory/16-signal-flow-graphs-1#From a block diagram to a graph|From a block diagram to a graph]]
   - [[control-theory/16-signal-flow-graphs-1#Converting the overlapping-loop diagram|Converting the overlapping-loop diagram]]
   - [[control-theory/16-signal-flow-graphs-1#Its paths and loops|Its paths and loops]]
   - [[control-theory/16-signal-flow-graphs-1#Worked example 2: a block diagram becomes a graph|Worked examples]] (4): start at the first and work through all 4
11. **[[control-theory/19-time-response-1|Performance criteria]]**
   - [[control-theory/19-time-response-1#What time response is|What time response is]]
   - [[control-theory/19-time-response-1#First-order systems|First-order systems]]
   - [[control-theory/19-time-response-1#The car's first-order response|The car's first-order response]]
   - [[control-theory/19-time-response-1#Worked example 1: a first-order step, with fresh numbers|Worked examples]] (2): start at the first and work through all 2
   - [[control-theory/19-time-response-1#Forced and natural response|Forced and natural response]]
   - [[control-theory/19-time-response-1#Worked example 2: forced and natural parts, split by hand|Worked examples]] (2): start at the first and work through all 2
   - [[control-theory/19-time-response-1#Reading a first-order step response|Reading a first-order step response]]
   - [[control-theory/19-time-response-1#Worked example 3: reading a model off a first-order plot|Worked examples]] (2): start at the first and work through all 2
12. **[[control-theory/23-stability-1|Stability]]**
   - [[control-theory/23-stability-1#What stability means|What stability means]]
   - [[control-theory/23-stability-1#The three cases|The three cases]]
   - [[control-theory/23-stability-1#Routh–Hurwitz: the free check first|Routh–Hurwitz: the free check first]]
   - [[control-theory/23-stability-1#Worked example 1: the free check, and where it stops|Worked examples]] (2): start at the first and work through all 2
   - [[control-theory/23-stability-1#The Routh array|The Routh array]]
   - [[control-theory/23-stability-1#Worked example 2: counting right-half-plane roots on a cubic|Worked examples]] (2): start at the first and work through all 2
13. **[[control-theory/26-steady-state-error-1|Steady-state error]]**
   - [[control-theory/26-steady-state-error-1#What steady-state error is|What steady-state error is]]
   - [[control-theory/26-steady-state-error-1#Test inputs|Test inputs]]
   - [[control-theory/26-steady-state-error-1#The car's missing 1.82 m/s|The car's missing 1.82 m/s]]
   - [[control-theory/26-steady-state-error-1#Worked example 1: a position constant and a scaled step|Worked examples]] (2): start at the first and work through all 2
   - [[control-theory/26-steady-state-error-1#The integrator table|The integrator table]]
   - [[control-theory/26-steady-state-error-1#The three error constants|The three error constants]]
14. **[[control-theory/36-root-locus-1|Root locus]]**
   - [[control-theory/36-root-locus-1#What the root locus is|What the root locus is]]
   - [[control-theory/36-root-locus-1#The six rules: where branches go|The six rules: where branches go]]
   - [[control-theory/36-root-locus-1#The six rules: special points|The six rules: special points]]
   - [[control-theory/36-root-locus-1#Drawing our loop's locus|Drawing our loop's locus]]
   - [[control-theory/36-root-locus-1#Drawing the locus: real-axis segments|Drawing the locus: real-axis segments]]
   - [[control-theory/36-root-locus-1#Drawing the locus: asymptotes|Drawing the locus: asymptotes]]
   - [[control-theory/36-root-locus-1#Drawing the locus: the breakaway point|Drawing the locus: the breakaway point]]
   - [[control-theory/36-root-locus-1#Drawing the locus: crossing the imaginary axis|Drawing the locus: crossing the imaginary axis]]
   - [[control-theory/36-root-locus-1#Drawing the locus: joining it up|Drawing the locus: joining it up]]
   - [[control-theory/36-root-locus-1#Reading a locus|Reading a locus]]
   - [[control-theory/36-root-locus-1#Pole–zero cancellation: a warning|Pole–zero cancellation: a warning]]
15. **[[control-theory/40-root-locus-design-1|Design with lead and lag compensators]]**
   - [[control-theory/40-root-locus-design-1#What design by root locus is|What design by root locus is]]
   - [[control-theory/40-root-locus-design-1#What adding poles and zeros does|What adding poles and zeros does]]
   - [[control-theory/40-root-locus-design-1#The lead compensator|The lead compensator]]
   - [[control-theory/40-root-locus-design-1#Lead design worked: the setup|Lead design worked: the setup]]
   - [[control-theory/40-root-locus-design-1#Lead design worked: the angles|Lead design worked: the angles]]
   - [[control-theory/40-root-locus-design-1#The bisector method|The bisector method]]
   - [[control-theory/40-root-locus-design-1#The lag compensator|The lag compensator]]
   - [[control-theory/40-root-locus-design-1#Lag design worked|Lag design worked]]
   - [[control-theory/41-root-locus-design-2#Worked example 1: a lead design from an angle deficiency|Worked examples]] (6): start at the first and work through all 6
   - [[control-theory/41-root-locus-design-2#Runnable check: deficiency and lag ratio|Runnable check: deficiency and lag ratio]]
16. **[[control-theory/41a-robust-design-with-the-root-locus|Robust design with the root locus]]**
   - [[control-theory/41a-robust-design-with-the-root-locus#What robust design with the root locus is|What robust design with the root locus is]]
   - [[control-theory/41a-robust-design-with-the-root-locus#Robust design on one page|Robust design on one page]]
   - [[control-theory/41a-robust-design-with-the-root-locus#Worked example 1: a gain margin read off the locus|Worked examples]] (4): start at the first and work through all 4
   - [[control-theory/41a-robust-design-with-the-root-locus#Your turn: a root contour|Your turn: a root contour]]
   - [[control-theory/41a-robust-design-with-the-root-locus#Worked example 3: the root sensitivity of a pole|Worked examples]] (6): start at the first and work through all 6
   - [[control-theory/41a-robust-design-with-the-root-locus#Your turn: a robust nominal gain|Your turn: a robust nominal gain]]
17. **[[control-theory/42-frequency-response-1|Bode plots]]**
   - [[control-theory/42-frequency-response-1#What frequency response is|What frequency response is]]
   - [[control-theory/42-frequency-response-1#Why engineers love it|Why engineers love it]]
   - [[control-theory/42-frequency-response-1#Bode plots and decibels|Bode plots and decibels]]
   - [[control-theory/42-frequency-response-1#The building blocks|The building blocks]]
   - [[control-theory/42-frequency-response-1#One pole in detail|One pole in detail]]
   - [[control-theory/42-frequency-response-1#Sketching by hand|Sketching by hand]]
   - [[control-theory/42-frequency-response-1#Sketching our loop|Sketching our loop]]
   - [[control-theory/42-frequency-response-1#Our loop's Bode plot|Our loop's Bode plot]]
   - [[control-theory/42-frequency-response-1#Second-order resonance|Second-order resonance]]
   - [[control-theory/42-frequency-response-1#Why resonance is dangerous|Why resonance is dangerous]]
18. **[[control-theory/48-nyquist-1|Nyquist diagrams]]**
   - [[control-theory/48-nyquist-1#What the Nyquist plot is|What the Nyquist plot is]]
   - [[control-theory/48-nyquist-1#Why the point −1|Why the point −1]]
   - [[control-theory/48-nyquist-1#The criterion|The criterion]]
   - [[control-theory/48-nyquist-1#The two cases in practice|The two cases in practice]]
   - [[control-theory/48-nyquist-1#Our loop on a Nyquist plot|Our loop on a Nyquist plot]]
   - [[control-theory/48-nyquist-1#Reading margins off the plot|Reading margins off the plot]]
   - [[control-theory/48-nyquist-1#Margins can lie|Margins can lie]]
   - [[control-theory/48-nyquist-1#What a good $M_s$ guarantees|What a good $M_s$ guarantees]]
19. **[[control-theory/50-nyquist-3|Polar plots]]**
   - [[control-theory/50-nyquist-3#What sketching a polar plot is|What sketching a polar plot is]]
   - [[control-theory/50-nyquist-3#The basic shapes|The basic shapes]]
   - [[control-theory/50-nyquist-3#The sketching procedure|The sketching procedure]]
   - [[control-theory/50-nyquist-3#Worked: a type-0 third-order loop|Worked: a type-0 third-order loop]]
   - [[control-theory/50-nyquist-3#The type-0 loop's plot and verdict|The type-0 loop's plot and verdict]]
   - [[control-theory/50-nyquist-3#Poles at the origin: closing the contour|Poles at the origin: closing the contour]]
   - [[control-theory/50-nyquist-3#Worked: our type-1 loop sketched|Worked examples]] (7): start at the first and work through all 7
   - [[control-theory/50-nyquist-3#Runnable check: the sketch points themselves|Runnable check: the sketch points themselves]]
20. **[[control-theory/53-inverse-nyquist-plots-1|Inverse Nyquist plots]]**
   - [[control-theory/53-inverse-nyquist-plots-1#What the inverse Nyquist plot is|What the inverse Nyquist plot is]]
   - [[control-theory/53-inverse-nyquist-plots-1#The mapping, in rules|The mapping, in rules]]
   - [[control-theory/53-inverse-nyquist-plots-1#Reading the margins off the inverse plot|Reading the margins off the inverse plot]]
   - [[control-theory/53-inverse-nyquist-plots-1#Counting encirclements on the inverse plot|Counting encirclements on the inverse plot]]
   - [[control-theory/53-inverse-nyquist-plots-1#The sensitivity circle, inverted|The sensitivity circle, inverted]]
21. **[[control-theory/55-state-space-1|State-space description of control systems]]**
   - [[control-theory/55-state-space-1#What state space is|What state space is]]
   - [[control-theory/55-state-space-1#What "state" really means|What "state" really means]]
   - [[control-theory/55-state-space-1#The suspension in state space|The suspension in state space]]
   - [[control-theory/55-state-space-1#Watching the state move|Watching the state move]]
   - [[control-theory/55-state-space-1#Many coordinate choices, one system|Many coordinate choices, one system]]
   - [[control-theory/55-state-space-1#Why bother|Why bother]]
   - [[control-theory/55-state-space-1#Many inputs and outputs|Many inputs and outputs]]
   - [[control-theory/55-state-space-1#Worked example 1: a fresh mass, spring and damper in matrices|Worked examples]] (6): start at the first and work through all 6
   - [[control-theory/55-state-space-1#Runnable check: step the state equation|Runnable check: step the state equation]]
22. **[[control-theory/60-analogue-computer-simulation|Analogue computer simulation of control systems]]**
   - [[control-theory/60-analogue-computer-simulation#What analogue computer simulation is|What analogue computer simulation is]]
   - [[control-theory/60-analogue-computer-simulation#The three building blocks|The three building blocks]]
   - [[control-theory/60-analogue-computer-simulation#Worked example 1: patching a first-order equation|Worked examples]] (8): start at the first and work through all 8
   - [[control-theory/60-analogue-computer-simulation#Runnable check: simulating the patch in Python|Runnable check: simulating the patch in Python]]
23. **[[control-theory/75-optimal-control-7|Optimal control and LQR]]**
   - [[control-theory/75-optimal-control-7#What continuous-time optimal control is|What continuous-time optimal control is]]
   - [[control-theory/75-optimal-control-7#The Euler–Lagrange equations|The Euler–Lagrange equations]]
   - [[control-theory/75-optimal-control-7#The worked problem: charging an inductor|The worked problem: charging an inductor]]
   - [[control-theory/75-optimal-control-7#The worked problem: finding c|The worked problem: finding c]]
   - [[control-theory/75-optimal-control-7#Why the voltage rises|Why the voltage rises]]
   - [[control-theory/75-optimal-control-7#A second-order plant: the suspension test|A second-order plant: the suspension test]]
   - [[control-theory/75-optimal-control-7#When you need a computer|When you need a computer]]
   - [[control-theory/77-lqr-1#What LQR is|What LQR is]]
   - [[control-theory/77-lqr-1#The LQR solution|The LQR solution]]
   - [[control-theory/77-lqr-1#A scalar LQR on the car|A scalar LQR on the car]]
   - [[control-theory/77-lqr-1#Choosing Q and R|Choosing Q and R]]
   - [[control-theory/77-lqr-1#The tuning loop|The tuning loop]]
   - [[control-theory/77-lqr-1#Why it beats pole placement|Why it beats pole placement]]
24. **[[control-theory/112a-adaptive-control-mrac-and-self-tuning-regulators|Adaptive control]]**
   - [[control-theory/112a-adaptive-control-mrac-and-self-tuning-regulators#What adaptive control is|What adaptive control is]]
   - [[control-theory/112a-adaptive-control-mrac-and-self-tuning-regulators#The MRAC loop|The MRAC loop]]
   - [[control-theory/112a-adaptive-control-mrac-and-self-tuning-regulators#The MIT rule on one page|The MIT rule on one page]]
   - [[control-theory/112a-adaptive-control-mrac-and-self-tuning-regulators#Worked example 1: the ideal gain for three plants|Worked examples]] (2): start at the first and work through all 2
   - [[control-theory/112a-adaptive-control-mrac-and-self-tuning-regulators#Your turn: an MIT-rule step|Your turn: an MIT-rule step]]
   - [[control-theory/112a-adaptive-control-mrac-and-self-tuning-regulators#Worked example 3: watching the gain converge|Worked examples]] (4): start at the first and work through all 4
   - [[control-theory/112a-adaptive-control-mrac-and-self-tuning-regulators#Your turn: estimate and retune|Your turn: estimate and retune]]
   - [[control-theory/112a-adaptive-control-mrac-and-self-tuning-regulators#Choosing: scheduling, MRAC or self-tuning|Choosing: scheduling, MRAC or self-tuning]]

## Whole papers and mock exams

For timed practice, sit a whole paper closed-book, then mark it with the worked answers.

- [[control-theory/ssg-435-question-bank#2024/25 paper|2024/25 paper]]
- [[control-theory/ssg-435-question-bank#2023/24 paper|2023/24 paper]]
- [[control-theory/ssg-435-question-bank#2021/22 paper|2021/22 paper]]
- [[control-theory/ssg-435-question-bank#Other questions from the earlier papers|Other questions from the earlier papers]]

## About this page

The details come from the old UNILAG B.Sc. Systems Engineering curriculum. Where one line of the outline named several topics, each one is listed on its own. The topics are listed in the order you learn them, which is not always the order of the official outline. A topic whose lesson isn't written yet opens its Coming soon page. A topic marked *coming soon* gets its parts listed once its lesson is written.

Back to [[old-unilag-systems-engineering/index|all courses]].
