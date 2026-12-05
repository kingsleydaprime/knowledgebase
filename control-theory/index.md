# Control Theory

## What control theory is

Control theory is the maths of making a system do what you want, automatically, by measuring it and correcting it over and over.

Think of a room thermostat. It measures the temperature, compares it with what you set, and switches the heating on or off to close the gap. That's a **feedback loop**: measure, compare, correct, again and again. The same idea keeps a car's cruise control at a steady speed, a drone level in the wind, a robot arm on its path and a rocket upright.

The surprise is how easily it goes wrong. Correct too hard and the system overshoots and swings back and forth; correct too slowly and it never quite gets there; and a delay in measuring can make a well-meant loop shake itself apart. Control theory gives you the tools to predict that, and to design loops that are both fast and steady.

Software engineers meet it more than they realise: the internet slowing senders down when it's busy, cloud services adding servers under load, and rate limiting are all feedback loops with the same problems.

## What you'll be able to do

By the end you will be able to:
- write the equations of a circuit, a machine or a motor, and turn them into a transfer function;
- simplify a diagram of a whole control system into one formula;
- predict how a system responds: how fast, how much it overshoots, and how close it gets to its target;
- tune a PID controller, the most common controller in the world, and write it as code that works on real hardware;
- tell whether a loop is stable, how much safety margin it has, and design a compensator to fix it;
- describe systems with many inputs and outputs using matrices, and estimate what you can't measure;
- design the best controller for a stated goal, including when the actuators have limits;
- analyse systems that aren't linear, and prove they're stable.

## Where to start

**Before you start:** [[mathematics/06-calculus/02-calculus-1/01-preview/01-preview|calculus]], including derivatives, and complex numbers. From lesson 33 on you also need [[mathematics/04-linear-algebra/index|linear algebra]] (matrices and eigenvalues).

**Start with 01** and read in order. One example runs through most of the subject: a car's cruise control, then its suspension, then a pendulum for the nonlinear part. Parts 2 to 7 (lessons 03 to 29) are classical control and build on each other; parts 8 to 10 are modern control; part 11 is nonlinear systems.

If you're studying for a university control course, parts 2 to 7 follow the usual first-course syllabus: modelling, block diagrams, signal flow graphs, time response, steady-state error, Routh, root locus, Bode and Nyquist. The [[control-theory/optimal-control-problem-bank|optimal control problem bank]] has every problem from the author's optimal-control sheets, each pointing to its lesson.

### Part 1: Getting oriented

1. [[control-theory/01-what-control-theory-is-1|01 — What Control Theory Is 1: The Feedback Loop]]: the feedback loop: open versus closed loops, the names of each part, and what feedback does to a disturbance.
2. [[control-theory/02-what-control-theory-is-2|02 — What Control Theory Is 2: Costs, Feedforward and Requirements]]: what feedback costs, acting ahead with feedforward, and the six numbers a good loop must meet.

### Part 2: Modelling physical systems

3. [[control-theory/03-modelling-1|03 — Modelling 1: From Physics to Transfer Functions]]: turning physics into a differential equation, then into a transfer function, and what poles and zeros mean.
4. [[control-theory/04-modelling-2|04 — Modelling 2: Transfer Functions of Electrical Circuits]]: transfer functions of circuits from impedances, mesh analysis and op-amps.
5. [[control-theory/05-modelling-3|05 — Modelling 3: Translational Mechanical Systems]]: masses, springs and dampers: writing the equation at each moving point.
6. [[control-theory/06-modelling-4|06 — Modelling 4: Rotational Systems, Gears and the DC Motor]]: rotating systems, gear trains and the DC motor.
7. [[control-theory/07-modelling-5|07 — Modelling 5: Linearisation and System Identification]]: making a curved plant straight near one operating point, and measuring a model you can't derive.
8. [[control-theory/08-modelling-6|08 — Modelling 6: Thermal and Fluid Systems]]: coming soon — thermal resistance and capacitance, and liquid-level and fluid-flow models.

### Part 3: Block diagrams and signal flow graphs

9. [[control-theory/09-block-diagrams-1|09 — Block Diagrams 1: Connections and the Feedback Rule]]: drawing a system as connected blocks, and the series, parallel and feedback rules.
10. [[control-theory/10-block-diagrams-2|10 — Block Diagrams 2: Reduction Rules]]: reducing a complicated diagram to one block by moving summing and take-off points.
11. [[control-theory/11-block-diagrams-3|11 — Block Diagrams 3: Multiple Inputs and Disturbances]]: systems with a reference and a disturbance, handled one input at a time.
12. [[control-theory/12-signal-flow-graphs-1|12 — Signal Flow Graphs 1: Nodes, Branches and Loops]]: drawing a system as nodes and arrows, and listing its paths and loops.
13. [[control-theory/13-signal-flow-graphs-2|13 — Signal Flow Graphs 2: Mason's Gain Formula]]: Mason's formula: the transfer function in one step from a signal flow graph.

### Part 4: Time response and stability

14. [[control-theory/14-time-response-1|14 — Time Response 1: First- and Second-Order Systems]]: how first- and second-order systems respond to a step, and the numbers you design against.
15. [[control-theory/15-time-response-2|15 — Time Response 2: Dominant Poles, Delay and Step Tests]]: when high-order plants act like second-order ones, why delay is so harmful, and models from step tests.
16. [[control-theory/16-stability-1|16 — Stability 1: What Stability Means and Routh–Hurwitz]]: what makes a loop stable, and testing it without solving for the poles.
17. [[control-theory/17-stability-2|17 — Stability 2: Routh's Special Cases and Stability Design]]: the two ways the Routh table breaks, and finding the range of a gain that keeps a loop stable.

### Part 5: Steady-state error and PID control

18. [[control-theory/18-steady-state-error-1|18 — Steady-State Error 1: Test Inputs and Error Constants]]: the error left once a response settles, and how the number of integrators decides it.
19. [[control-theory/19-steady-state-error-2|19 — Steady-State Error 2: Non-Unity Feedback and Disturbances]]: error with a sensor in the feedback path, and error caused by disturbances.
20. [[control-theory/20-sensitivity-to-parameter-changes|20 — Sensitivity to Parameter Changes]]: coming soon — how a loop's response shifts when the plant's parameters drift, and how feedback reduces that.
21. [[control-theory/21-pid-control-1|21 — PID Control 1: The Three Terms]]: what P, I and D each do, the windup bug, and why D is filtered.
22. [[control-theory/22-pid-control-2|22 — PID Control 2: Tuning and Implementation]]: choosing the three gains, and a working PID program with every practical fix.

### Part 6: The root locus

23. [[control-theory/23-root-locus-1|23 — Root Locus 1: Sketching the Locus]]: drawing where the closed-loop poles go as the gain rises.
24. [[control-theory/24-root-locus-2|24 — Root Locus 2: Test Points, Departure Angles and Positive Feedback]]: testing points, departure angles, finding the gain, and the positive-feedback locus.
25. [[control-theory/25-root-locus-design|25 — Design by Root Locus: Lead and Lag Compensators]]: reshaping the locus with lead and lag compensators to meet a specification.

### Part 7: Frequency response and Nyquist

26. [[control-theory/26-frequency-response-1|26 — Frequency Response 1: Bode Plots]]: how a system treats slow and fast wiggles, drawn as Bode plots.
27. [[control-theory/27-frequency-response-2|27 — Frequency Response 2: Loop Shaping, Bandwidth and Margins]]: shaping a loop by its Bode plot, and the gain and phase margins that say how safe it is.
28. [[control-theory/28-frequency-response-3|28 — Frequency Response 3: Reading Bode Plots and Design by Gain Adjustment]]: reading a Bode plot backwards, setting margins by choosing the gain, and closed-loop bandwidth.
29. [[control-theory/29-nyquist-1|29 — Nyquist 1: The Nyquist Criterion]]: deciding stability by counting how often one curve goes around −1.
30. [[control-theory/30-nyquist-2|30 — Nyquist 2: Sketching Polar and Nyquist Plots]]: sketching polar and Nyquist plots by hand.
31. [[control-theory/31-nyquist-3|31 — Nyquist 3: Uncertainty and Fundamental Limits]]: how wrong a model can be, and the limits no controller can beat.
32. [[control-theory/32-inverse-nyquist-plots|32 — Inverse Nyquist Plots]]: coming soon — plotting 1/G and reading stability from the inverse plot.

### Part 8: State space and estimation

33. [[control-theory/33-state-space-1|33 — State Space 1: States and the State Equation]]: describing a system by a list of numbers, its state, and matrix equations.
34. [[control-theory/34-state-space-2|34 — State Space 2: Solution, Eigenvalues and Conversions]]: solving the state equation, and why the eigenvalues are the poles.
35. [[control-theory/35-state-space-3|35 — State Space 3: From Transfer Function to State Space]]: turning a transfer function into a state-space model.
36. [[control-theory/36-state-space-4|36 — State Space 4: Solving the State Equation with Laplace]]: solving the state equation with Laplace, and diagonalising.
37. [[control-theory/37-analogue-computer-simulation|37 — Analogue Computer Simulation]]: coming soon — simulating a control system with integrators, summers and gains.
38. [[control-theory/38-controllability-and-observability|38 — Controllability and Observability]]: whether the inputs can steer, and the sensors see, every part of a system.
39. [[control-theory/39-pole-placement|39 — Pole Placement]]: feeding back every state to put the poles exactly where you choose.
40. [[control-theory/40-observers|40 — Observers]]: estimating the states you can't measure with a model that corrects itself.
41. [[control-theory/41-kalman-filter|41 — The Kalman Filter]]: the best estimator when sensors and model are both noisy.

### Part 9: Optimal control

42. [[control-theory/42-optimal-control-1|42 — Optimal Control 1: The Performance Index and the Discrete Recipe]]: choosing the inputs that make a cost smallest, and the Hamiltonian recipe.
43. [[control-theory/43-optimal-control-2|43 — Optimal Control 2: Minimum-Energy Control and Deadbeat]]: reaching a target with the least effort, and the fastest possible discrete controller.
44. [[control-theory/44-optimal-control-3|44 — Optimal Control 3: The Discrete Riccati Equation]]: turning an optimal plan into feedback with the Riccati equation.
45. [[control-theory/45-optimal-control-4|45 — Optimal Control 4: Continuous Time and the Euler–Lagrange Equations]]: the same recipe for continuous-time plants.
46. [[control-theory/46-lqr|46 — LQR]]: the standard optimal controller, tuned by saying what you care about.
47. [[control-theory/47-lqg-and-mpc|47 — LQG and MPC]]: adding a Kalman filter to LQR, and model predictive control for systems with limits.

### Part 10: Digital control

48. [[control-theory/48-digital-control-1|48 — Digital Control 1: Sampling and the z-Transform]]: what running a controller on a computer does to a loop, and the z-transform.
49. [[control-theory/49-digital-control-2|49 — Digital Control 2: Discretising and Implementing a Controller]]: turning a controller into safe code, and what goes wrong on real hardware.

### Part 11: Nonlinear systems

50. [[control-theory/50-nonlinear-systems|50 — Nonlinear Systems]]: what nonlinearity is, equilibrium points, and why stability becomes local.
51. [[control-theory/51-phase-plane-1|51 — Phase Plane 1: Trajectories, Vector Fields and Isoclines]]: drawing every motion of a two-state system as curves in one picture.
52. [[control-theory/52-phase-plane-2|52 — Phase Plane 2: The Equilibria of Linear Systems]]: the six shapes a linear system's portrait can take.
53. [[control-theory/53-phase-plane-3|53 — Phase Plane 3: Linearising Around an Equilibrium]]: classifying a nonlinear system's equilibria from its linearisation, and when that fails.
54. [[control-theory/54-limit-cycles-1|54 — Limit Cycles 1: Stable, Unstable and Semi-Stable]]: self-sustaining oscillations, and their three kinds.
55. [[control-theory/55-limit-cycles-2|55 — Limit Cycles 2: Proving They Exist or Don't]]: proving an oscillation exists or can't exist, without solving anything.
56. [[control-theory/56-lienards-equation-and-relaxation-oscillations|56 — Liénard's Equation and Relaxation Oscillations]]: coming soon — Liénard's equation, when it has a limit cycle, and the slow-fast relaxation oscillations of the Van der Pol circuit.
57. [[control-theory/57-lyapunov-stability-1|57 — Lyapunov Stability 1: What Stable Means]]: exactly what "stable" means, and why converging isn't enough.
58. [[control-theory/58-lyapunov-stability-2|58 — Lyapunov Stability 2: The Direct Method]]: proving stability with an energy-like function that never increases.
59. [[control-theory/59-lyapunov-stability-3|59 — Lyapunov Stability 3: Global Stability, LaSalle and Discrete Time]]: stability for every starting state, LaSalle's idea, and discrete time.
60. [[control-theory/60-lyapunov-stability-4|60 — Lyapunov Stability 4: The Lyapunov Equation and the Indirect Method]]: computing that function for linear systems, and why linearisation works.
61. [[control-theory/61-absolute-stability-1|61 — Absolute Stability 1: The Circle Criterion]]: coming soon — a loop with a sector nonlinearity, and the circle criterion for its stability.
62. [[control-theory/62-absolute-stability-2|62 — Absolute Stability 2: The Popov Criterion]]: coming soon — the Popov criterion and the Popov plot.
63. [[control-theory/63-envelope-methods|63 — Envelope Methods]]: coming soon — bounding a nonlinear system's response with envelopes.
64. [[control-theory/64-nonlinear-design-1|64 — Nonlinear Design 1: Describing Functions and Gain Scheduling]]: predicting oscillations caused by hard nonlinearities, and gain scheduling.
65. [[control-theory/65-nonlinear-design-2|65 — Nonlinear Design 2: Feedback Linearisation, Sliding Mode and Adaptive Control]]: cancelling, overpowering or learning a nonlinearity.
66. [[control-theory/66-where-control-is-going|66 — Where Control Is Going]]: where control is heading, and what to take away from the subject.

## Practice

- [[control-theory/projects|Projects]]: hands-on tasks with a clear "done when".
- **The best first experiment:** a motor that follows a knob. Close the loop yourself, turn up the gain, and watch it start to swing. Lessons 21 and 22 become concrete in an afternoon.
- [[control-theory/optimal-control-problem-bank|Optimal control problem bank]]: worked problems with answers to check against.

## Key ideas to remember

1. **Feedback is measure, compare, correct.** It handles disturbances and imperfect models, and it can also cause swinging. → [[control-theory/01-what-control-theory-is-1|01]]
2. **Delay is the enemy.** It costs phase margin and gives nothing back. → [[control-theory/15-time-response-2|15]]
3. **Each integrator in the loop removes the steady-state error for one more kind of input.** That's why the I in PID matters. → [[control-theory/18-steady-state-error-1|18]]
4. **Every real PID needs anti-windup, a filtered D, and D taken from the measurement.** → [[control-theory/21-pid-control-1|21]]
5. **Cancelling an unstable part of a system hides it rather than fixing it.** → [[control-theory/38-controllability-and-observability|38]]
6. **For nonlinear systems, stability belongs to a region, not the whole system.** → [[control-theory/50-nonlinear-systems|50]]
7. **A good model beats a clever controller.** Most control failures are really modelling failures. → [[control-theory/66-where-control-is-going|66]]

## Related

- [[robotics/index|Robotics]]: the biggest user of this subject.
- [[hardware/index|Hardware & Embedded]]: where controllers run.
- [[networking/08-congestion-control|Congestion Control]]: a feedback loop running across the internet.
- [[digital-signal-processing/index|Digital Signal Processing]]: the closely related maths of signals and filters.

---

## About this course

- **Size:** 58 lessons, plus an optimal-control problem bank and projects.
- **Where it came from:** first written in August 2026 from reference sources (13 lessons). Rebuilt in November 2026 to the course standard and extended from the author's course materials: A. M. Hussein's *Control Engineering* chapters (Benha University) for modelling, block diagrams, signal flow graphs, state variables, time response, steady-state error, stability, the root locus, Bode and Nyquist; F. Abdollahi's *Nonlinear Control* lecture on phase-plane analysis; the MIT OpenCourseWare 6.241J chapter on Lyapunov stability; and problem sheets from F. L. Lewis's *Optimal Control*.
- **Checked:** every worked number, quiz answer and diagram is computed in `scripts/diagrams/control_theory.py`, which asserts the lessons' values before drawing.
- **What's still `[reference]`:** nothing here has been validated on real hardware by the author; the hardware warnings come from other people's experience.
