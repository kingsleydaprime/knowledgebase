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

**Before you start:** [[mathematics/06-calculus/02-calculus-1/01-preview/01-preview|calculus]], including derivatives, and complex numbers. From lesson 49 on you also need [[mathematics/04-linear-algebra/index|linear algebra]] (matrices and eigenvalues).

**Start with 01** and read in order. One example runs through most of the subject: a car's cruise control, then its suspension, then a pendulum for the nonlinear part. Parts 2 to 7 (lessons 03 to 45) are classical control and build on each other; parts 8 to 10 are modern control; part 11 is nonlinear systems.

If you're studying for a university control course, parts 2 to 7 follow the usual first-course syllabus: modelling, block diagrams, signal flow graphs, time response, steady-state error, Routh, root locus, Bode and Nyquist. The [[control-theory/optimal-control-problem-bank|optimal control problem bank]] has every problem from the author's optimal-control sheets, each pointing to its lesson.

### Part 1: Getting oriented

0. [[control-theory/00-introduction|00 — Introduction to Control Theory]]: what control theory is, why feedback exists, the broad route through all eleven parts, and what mathematics to have ready before 01.
1. [[control-theory/01-what-control-theory-is-1|01 — What Control Theory Is 1: The Feedback Loop]]: the feedback loop: open versus closed loops, the names of each part, and what feedback does to a disturbance.
2. [[control-theory/02-what-control-theory-is-2|02 — What Control Theory Is 2: Costs, Feedforward and Requirements]]: what feedback costs, acting ahead with feedforward, and the six numbers a good loop must meet.

### Part 2: Modelling physical systems

3. [[control-theory/03-modelling-1|03 — Modelling 1: From Physics to Transfer Functions]]: turning physics into a differential equation, then into a transfer function you can read the DC gain from.
4. [[control-theory/04-modelling-2|04 — Modelling 2: Poles and Zeros]]: what a transfer function's poles and zeros tell you, worked on a tank and a suspension.
5. [[control-theory/05-modelling-3|05 — Modelling 3: Transfer Functions of Electrical Circuits]]: transfer functions of circuits from impedances, mesh analysis and op-amps, and why loading stops stages simply multiplying.
6. [[control-theory/06-modelling-4|06 — Modelling 4: Electrical Circuits, Worked]]: four circuits worked from start to finish: a hidden high-pass, a non-inverting PI, loading and a two-loop network.
7. [[control-theory/07-modelling-5|07 — Modelling 5: Translational Mechanical Systems]]: masses, springs and dampers: writing the equation at each moving point.
8. [[control-theory/08-modelling-6|08 — Modelling 6: Rotational Systems, Gears and the DC Motor]]: rotating systems, gear trains and the DC motor, joined into one block diagram.
9. [[control-theory/09-modelling-7|09 — Modelling 7: Rotational Systems and the DC Motor, Worked]]: a two-inertia system, a load reflected through gears, motor constants from a curve, and a geared motor end to end.
10. [[control-theory/10-modelling-8|10 — Modelling 8: Linearisation and System Identification]]: making a curved plant straight near one operating point, and measuring a model you can't derive.
11. [[control-theory/11-modelling-9|11 — Modelling 9: Thermal Systems]]: thermal resistance and capacitance, and the same first-order lag in heat, fluid and electrical systems.
12. [[control-theory/12-modelling-10|12 — Modelling 10: Fluid Systems]]: liquid-level and fluid-flow models, including linearising a tank with an orifice outlet.

### Part 3: Block diagrams and signal flow graphs

13. [[control-theory/13-block-diagrams-1|13 — Block Diagrams 1: Connections and the Feedback Rule]]: drawing a system as connected blocks, and the series, parallel and feedback rules.
14. [[control-theory/14-block-diagrams-2|14 — Block Diagrams 2: Reduction Rules]]: reducing a complicated diagram to one block by moving summing and take-off points.
15. [[control-theory/15-block-diagrams-3|15 — Block Diagrams 3: Multiple Inputs and Disturbances]]: systems with a reference and a disturbance, handled one input at a time.
16. [[control-theory/16-signal-flow-graphs-1|16 — Signal Flow Graphs 1: Nodes, Branches and Loops]]: drawing a system as nodes and arrows, and listing its paths and loops.
17. [[control-theory/17-signal-flow-graphs-2|17 — Signal Flow Graphs 2: Mason's Gain Formula]]: Mason's formula: the determinant, the cofactors, and the transfer function in one step from a signal flow graph.
18. [[control-theory/18-signal-flow-graphs-3|18 — Signal Flow Graphs 3: Mason's Gain Formula, Worked]]: three graphs worked by Mason's formula, including the slip with loops that touch nothing, and the procedure step by step.

### Part 4: Time response and stability

19. [[control-theory/19-time-response-1|19 — Time Response 1: First-Order Systems]]: how a first-order system responds to a step, the time constant, and reading a model off a plot.
20. [[control-theory/20-time-response-2|20 — Time Response 2: Second-Order Systems and Step Specifications]]: second-order systems, their four shapes, reading the poles, and the step specifications you design against.
21. [[control-theory/21-time-response-3|21 — Time Response 3: Dominant Poles and Time Delay]]: when a high-order plant acts like a second-order one, and why delay is so harmful.
22. [[control-theory/22-time-response-4|22 — Time Response 4: Reading a Step Test]]: getting a model from a recorded step test: dead time, time constant and gain, and the damping from a trace that rings.
23. [[control-theory/23-stability-1|23 — Stability 1: What Stability Means and the Routh Array]]: what makes a loop stable, and counting unstable poles with the Routh array without solving for them.
24. [[control-theory/24-stability-2|24 — Stability 2: Routh with the Gain Left In]]: keeping the gain as a letter in the Routh array to find the stable range, the ultimate gain and the frequency of oscillation.
- [[control-theory/checkpoint-1|Checkpoint 1: Feedback, Modelling, Diagrams and Time Response]]: a 1-hour test on lessons 01–24.
25. [[control-theory/25-stability-3|25 — Stability 3: Routh's Special Cases and Stability Design]]: the two ways the Routh table breaks, and finding the range of a gain that keeps a loop stable.

### Part 5: Steady-state error and PID control

26. [[control-theory/26-steady-state-error-1|26 — Steady-State Error 1: Test Inputs and Error Constants]]: the error left once a response settles, the three test inputs, and how the number of integrators decides it.
27. [[control-theory/27-steady-state-error-2|27 — Steady-State Error 2: Error Constants Worked and Designing a Gain]]: velocity and acceleration constants worked, one system under three inputs, and choosing a gain to meet an error limit.
28. [[control-theory/28-steady-state-error-3|28 — Steady-State Error 3: Non-Unity Feedback]]: error with a sensor in the feedback path, and why it can come out negative.
29. [[control-theory/29-steady-state-error-4|29 — Steady-State Error 4: Disturbances]]: error caused by a disturbance, and where an integrator must sit to remove it.
30. [[control-theory/30-sensitivity-to-parameter-changes-1|30 — Sensitivity to Parameter Changes 1: How Feedback Shrinks Drift]]: how much a loop's output shifts when the plant's gain drifts, and how feedback shrinks that.
31. [[control-theory/31-sensitivity-to-parameter-changes-2|31 — Sensitivity to Parameter Changes 2: Time Constants, Sensors and Peaking]]: drift in a time constant, why sensor drift passes straight through, and why the two sensitivity functions always add to one.
32. [[control-theory/32-pid-control-1|32 — PID Control 1: Proportional and Integral]]: what P, I and D each do, the offset P leaves, and the integral windup bug and its fixes.
33. [[control-theory/33-pid-control-2|33 — PID Control 2: The Derivative Term]]: the derivative term: why it is filtered, derivative kick, and why it struggles with dead time.
34. [[control-theory/34-pid-control-3|34 — PID Control 3: Tuning by Hand, Ziegler–Nichols and Lambda]]: choosing the three gains by hand, by the Ziegler–Nichols recipes and by lambda tuning.
35. [[control-theory/35-pid-control-4|35 — PID Control 4: Setpoint Weighting, Implementation and Cascade]]: setpoint weighting, a working PID program with every practical fix, and cascade control.

### Part 6: The root locus

36. [[control-theory/36-root-locus-1|36 — Root Locus 1: Sketching the Locus]]: the six rules for drawing where the closed-loop poles go as the gain rises, used on one loop from start to finish.
37. [[control-theory/37-root-locus-2|37 — Root Locus 2: Sketching the Locus, Worked]]: four fresh loci worked by the rules, and what adding a zero or a pole does to the shape.
38. [[control-theory/38-root-locus-3|38 — Root Locus 3: Test Points, Departure Angles and Positive Feedback]]: testing whether a point is on the locus, finding the gain there, departure angles, and the positive-feedback locus.
39. [[control-theory/39-root-locus-4|39 — Root Locus 4: Test Points and Angles, Worked]]: the point test, departure and arrival angles and the positive-feedback locus, each worked with fresh numbers.
40. [[control-theory/40-root-locus-design-1|40 — Design by Root Locus 1: Lead and Lag Compensators]]: reshaping the locus with lead and lag compensators to meet a specification.
41. [[control-theory/41-root-locus-design-2|41 — Design by Root Locus 2: Lead and Lag, Worked]]: a lead design and a lag design worked with fresh numbers, and what one added pole costs.

### Part 7: Frequency response and Nyquist

42. [[control-theory/42-frequency-response-1|42 — Frequency Response 1: Bode Plots]]: how a system treats slow and fast wiggles, drawn as Bode plots.
43. [[control-theory/43-frequency-response-2|43 — Frequency Response 2: Loop Shaping, Bandwidth and Margins]]: shaping a loop by its Bode plot, and the gain and phase margins that say how safe it is.
44. [[control-theory/44-frequency-response-3|44 — Frequency Response 3: Reading Bode Plots and Design by Gain Adjustment]]: reading a Bode plot backwards, setting margins by choosing the gain, and closed-loop bandwidth.
45. [[control-theory/45-nyquist-1|45 — Nyquist 1: The Nyquist Criterion]]: deciding stability by counting how often one curve goes around −1.
46. [[control-theory/46-nyquist-2|46 — Nyquist 2: Sketching Polar and Nyquist Plots]]: sketching polar and Nyquist plots by hand.
47. [[control-theory/47-nyquist-3|47 — Nyquist 3: Uncertainty and Fundamental Limits]]: how wrong a model can be, and the limits no controller can beat.
48. [[control-theory/48-inverse-nyquist-plots|48 — Inverse Nyquist Plots]]: plotting 1/G and reading stability from the inverse plot.

### Part 8: State space and estimation

49. [[control-theory/49-state-space-1|49 — State Space 1: States and the State Equation]]: describing a system by a list of numbers, its state, and matrix equations.
- [[control-theory/checkpoint-2|Checkpoint 2: Stability Design, PID, Root Locus and Frequency Response]]: a 1-hour test on lessons 01–49, leaning on lessons 25–49.
50. [[control-theory/50-state-space-2|50 — State Space 2: Solution, Eigenvalues and Conversions]]: solving the state equation, and why the eigenvalues are the poles.
51. [[control-theory/51-state-space-3|51 — State Space 3: From Transfer Function to State Space]]: turning a transfer function into a state-space model.
52. [[control-theory/52-state-space-4|52 — State Space 4: Solving the State Equation with Laplace]]: solving the state equation with Laplace, and diagonalising.
53. [[control-theory/53-analogue-computer-simulation|53 — Analogue Computer Simulation]]: simulating a control system with integrators, summers and gains.
54. [[control-theory/54-controllability-and-observability|54 — Controllability and Observability]]: whether the inputs can steer, and the sensors see, every part of a system.
55. [[control-theory/55-pole-placement|55 — Pole Placement]]: feeding back every state to put the poles exactly where you choose.
56. [[control-theory/56-observers|56 — Observers]]: estimating the states you can't measure with a model that corrects itself.
57. [[control-theory/57-kalman-filter|57 — The Kalman Filter]]: the best estimator when sensors and model are both noisy.

### Part 9: Optimal control

58. [[control-theory/58-optimal-control-1|58 — Optimal Control 1: The Performance Index and the Discrete Recipe]]: choosing the inputs that make a cost smallest, and the Hamiltonian recipe.
59. [[control-theory/59-optimal-control-2|59 — Optimal Control 2: Minimum-Energy Control and Deadbeat]]: reaching a target with the least effort, and the fastest possible discrete controller.
60. [[control-theory/60-optimal-control-3|60 — Optimal Control 3: The Discrete Riccati Equation]]: turning an optimal plan into feedback with the Riccati equation.
61. [[control-theory/61-optimal-control-4|61 — Optimal Control 4: Continuous Time and the Euler–Lagrange Equations]]: the same recipe for continuous-time plants.
62. [[control-theory/62-lqr|62 — LQR]]: the standard optimal controller, tuned by saying what you care about.
63. [[control-theory/63-lqg-and-mpc|63 — LQG and MPC]]: adding a Kalman filter to LQR, and model predictive control for systems with limits.

### Part 10: Digital control

64. [[control-theory/64-digital-control-1|64 — Digital Control 1: Sampling and the z-Transform]]: what running a controller on a computer does to a loop, and the z-transform.
65. [[control-theory/65-digital-control-2|65 — Digital Control 2: Discretising and Implementing a Controller]]: turning a controller into safe code, and what goes wrong on real hardware.

### Part 11: Nonlinear systems

66. [[control-theory/66-nonlinear-systems|66 — Nonlinear Systems]]: what nonlinearity is, equilibrium points, and why stability becomes local.
- [[control-theory/checkpoint-3|Checkpoint 3: State Space, Optimal and Digital Control, Nonlinear Systems]]: a 1-hour test on lessons 01–66, leaning on lessons 50–66.
67. [[control-theory/67-phase-plane-1|67 — Phase Plane 1: Trajectories, Vector Fields and Isoclines]]: drawing every motion of a two-state system as curves in one picture.
68. [[control-theory/68-phase-plane-2|68 — Phase Plane 2: The Equilibria of Linear Systems]]: the six shapes a linear system's portrait can take.
69. [[control-theory/69-phase-plane-3|69 — Phase Plane 3: Linearising Around an Equilibrium]]: classifying a nonlinear system's equilibria from its linearisation, and when that fails.
70. [[control-theory/70-limit-cycles-1|70 — Limit Cycles 1: Stable, Unstable and Semi-Stable]]: self-sustaining oscillations, and their three kinds.
71. [[control-theory/71-limit-cycles-2|71 — Limit Cycles 2: Proving They Exist or Don't]]: proving an oscillation exists or can't exist, without solving anything.
72. [[control-theory/72-lienards-equation-and-relaxation-oscillations|72 — Liénard's Equation and Relaxation Oscillations]]: Liénard's equation, when it has a limit cycle, and the slow-fast relaxation oscillations of the Van der Pol circuit.
73. [[control-theory/73-lyapunov-stability-1|73 — Lyapunov Stability 1: What Stable Means]]: exactly what "stable" means, and why converging isn't enough.
74. [[control-theory/74-lyapunov-stability-2|74 — Lyapunov Stability 2: The Direct Method]]: proving stability with an energy-like function that never increases.
75. [[control-theory/75-lyapunov-stability-3|75 — Lyapunov Stability 3: Global Stability, LaSalle and Discrete Time]]: stability for every starting state, LaSalle's idea, and discrete time.
76. [[control-theory/76-lyapunov-stability-4|76 — Lyapunov Stability 4: The Lyapunov Equation and the Indirect Method]]: computing that function for linear systems, and why linearisation works.
77. [[control-theory/77-absolute-stability-1|77 — Absolute Stability 1: The Circle Criterion]]: a loop with a sector nonlinearity, and the circle criterion for its stability.
78. [[control-theory/78-absolute-stability-2|78 — Absolute Stability 2: The Popov Criterion]]: the Popov criterion and the Popov plot.
79. [[control-theory/79-envelope-methods|79 — Envelope Methods]]: bounding a nonlinear system's response with envelopes.
80. [[control-theory/80-nonlinear-design-1|80 — Nonlinear Design 1: Describing Functions and Gain Scheduling]]: predicting oscillations caused by hard nonlinearities, and gain scheduling.
81. [[control-theory/81-nonlinear-design-2|81 — Nonlinear Design 2: Feedback Linearisation, Sliding Mode and Adaptive Control]]: cancelling, overpowering or learning a nonlinearity.
82. [[control-theory/82-where-control-is-going|82 — Where Control Is Going]]: where control is heading, and what to take away from the subject.

### Further topics

83. [[control-theory/83-compensator-design|83 — Compensator Design]]: lead, lag, lead-lag and lag-lead compensators designed step by step. *Coming soon.*
84. [[control-theory/84-h2-and-h-infinity-control|84 — H2 and H-Infinity Control]]: H2 and H-infinity optimisation and performance tests. *Coming soon.*
85. [[control-theory/85-intelligent-controllers|85 — Intelligent Controllers]]: fuzzy, neural and other intelligent controllers. *Coming soon.*
86. [[control-theory/86-digital-control-algorithms|86 — Digital Control Algorithms]]: turning a controller into code that runs every sample. *Coming soon.*
87. [[control-theory/87-optimising-and-simulating-control-systems|87 — Optimising and Simulating Control Systems]]: tuning a controller by optimisation and checking it in simulation. *Coming soon.*
88. [[control-theory/88-networked-control-systems|88 — Networked Control Systems]]: control over a network with delays and lost messages. *Coming soon.*


## Practice

- [[control-theory/projects|Projects]]: hands-on tasks with a clear "done when".
- **The best first experiment:** a motor that follows a knob. Close the loop yourself, turn up the gain, and watch it start to swing. Lessons 32 and 34 become concrete in an afternoon.
- [[control-theory/optimal-control-problem-bank|Optimal control problem bank]]: worked problems with answers to check against.

## Test yourself

- [[control-theory/mock-exam-1|Mock Exam 1]]: a 3-hour whole-subject paper — answer any four of six questions, with worked answers.
- [[control-theory/mock-exam-2|Mock Exam 2]]: a second 3-hour whole-subject paper in the same format, with new questions.
- [[control-theory/mock-exam-3|Mock Exam 3]]: a third 3-hour whole-subject paper in the same format, with new questions.
- [[control-theory/question-bank|Control Theory Question Bank]]: extra worked practice questions for every part, with fresh numbers. No timer, no points.
- **Checkpoint exams**: 1-hour papers after lessons 24, 49 and 66, each covering everything so far. Each sits in the lesson list above at its point: [[control-theory/checkpoint-1|Checkpoint 1]], [[control-theory/checkpoint-2|Checkpoint 2]] and [[control-theory/checkpoint-3|Checkpoint 3]].

## Key ideas to remember

1. **Feedback is measure, compare, correct.** It handles disturbances and imperfect models, and it can also cause swinging. → [[control-theory/01-what-control-theory-is-1|01]]
2. **Delay is the enemy.** It costs phase margin and gives nothing back. → [[control-theory/21-time-response-3|21]]
3. **Each integrator in the loop removes the steady-state error for one more kind of input.** That's why the I in PID matters. → [[control-theory/26-steady-state-error-1|26]]
4. **Every real PID needs anti-windup, a filtered D, and D taken from the measurement.** → [[control-theory/33-pid-control-2|33]]
5. **Cancelling an unstable part of a system hides it rather than fixing it.** → [[control-theory/54-controllability-and-observability|54]]
6. **For nonlinear systems, stability belongs to a region, not the whole system.** → [[control-theory/66-nonlinear-systems|66]]
7. **A good model beats a clever controller.** Most control failures are really modelling failures. → [[control-theory/82-where-control-is-going|82]]

## Related

- [[signals-and-systems/index|Signals and Systems]]: the analog groundwork this subject builds on.
- [[robotics/index|Robotics]]: the biggest user of this subject.
- [[hardware/index|Hardware & Embedded]]: where controllers run.
- [[networking/08-congestion-control|Congestion Control]]: a feedback loop running across the internet.
- [[digital-signal-processing/index|Digital Signal Processing]]: the closely related maths of signals and filters.

---

## About this course

- **Size:** 88 lessons, plus an optimal-control problem bank, a question bank, checkpoint and mock exams, and projects.
- **Where it came from:** first written in August 2026 from reference sources (13 lessons). Rebuilt in November 2026 to the course standard and extended from the author's course materials: A. M. Hussein's *Control Engineering* chapters (Benha University) for modelling, block diagrams, signal flow graphs, state variables, time response, steady-state error, stability, the root locus, Bode and Nyquist; F. Abdollahi's *Nonlinear Control* lecture on phase-plane analysis; the MIT OpenCourseWare 6.241J chapter on Lyapunov stability; and problem sheets from F. L. Lewis's *Optimal Control*.
- **Checked:** every worked number, quiz answer and diagram is computed in `scripts/diagrams/control_theory.py`, `control_sweep.py` and `control_wave30.py`–`control_wave34.py` and `control_testing.py` (the question bank and papers), which assert the lessons' values before drawing.
- **What's still `[reference]`:** nothing here has been validated on real hardware by the author; the hardware warnings come from other people's experience.
