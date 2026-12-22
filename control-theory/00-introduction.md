---
id: 2a5a2b6e-79d6-466c-a143-aeaddd43c392
---

# Introduction to Control Theory

**Control theory is the mathematics of making a system do what you want, automatically, by measuring it and correcting it over and over.**

## Before you start
<!-- bite: f62a988f-51ed-4fd5-8b53-928d2f939787 -->

For [[control-theory/01-what-control-theory-is-1|lesson 01]] you need nothing beyond school algebra. For the subject as a whole you need [[mathematics/06-calculus/02-calculus-1/01-preview/01-preview|calculus]], including derivatives and complex numbers. From the state-space part onward you will also need [[mathematics/04-linear-algebra/index|linear algebra]], especially matrices and eigenvalues.

By the end of this lesson you can:

1. say in plain words what control theory is for and where you have met it already;
2. name the broad parts of the route, from modelling to nonlinear systems;
3. say honestly which mathematics to refresh before the later parts.

## What control theory is
<!-- bite: ee55b55f-12fd-4377-990c-abccb80c16da -->

Control theory is about behaviour over time. You set a target — a speed, temperature, level or position. Something acts on the system, the result is measured, the difference from the target is found, and a correction is applied. Repeating that loop lets a system cope with imperfect models, disturbances such as wind or a hill, drift, and instability. That is why it appears in a thermostat, cruise control, a drone staying level, and a robot arm.

The subject exists because feedback is powerful but easy to get wrong. Correct too weakly and the system never arrives; too strongly and it overshoots; with delay, a sensible loop can become unsteady. Control theory gives models, stability tests and design methods for judging those dangers in advance.

## Think of it like this
<!-- bite: cca6b6da-956f-4f7e-bbbb-50f90e1b8050 -->

Think of carrying a full cup of tea across a room. You watch the surface, notice it tilting one way, and tilt your hand the other way. You watch again, and correct again, many times a second. That repeating watch, compare and correct is the heart of feedback control.

**Where the analogy stops working.** Your brain adjusts how hard to correct without writing anything down. A controller only does what its equations say, so correcting too hard can make the system swing back and forth, and correcting with a delay can make it shake itself apart. Much of this subject is about getting "how hard" and "how soon" right, and predicting the result before building it.

## What you'll learn in this subject
<!-- bite: 6b612100-a202-45b5-9a94-b23c353bb2ef -->

The route is long, so read it only as an order of travel. The lessons build on each other and should be read in order.

- **What control theory is** — the feedback loop, its parts, what feedback costs, acting ahead, and the numbers a good loop must meet.
- **Modelling physical systems** — turning physics into equations and transfer functions, for electrical, mechanical, rotational, thermal and fluid systems, with linearisation and identifying a model from measurements.
- **Block diagrams and signal flow graphs** — drawing a whole system as connected blocks, reducing that picture, and reaching one transfer function.
- **Time response and stability** — how a response rises, overshoots and settles, and tests for whether a loop is stable at all.
- **Steady-state error and proportional–integral–derivative control** — the error left after settling, sensitivity to changing parts, and tuning and implementing the most common controller.
- **The root locus** — drawing where the closed-loop poles go as gain rises, and reshaping that path to meet a specification.
- **Frequency response and Nyquist methods** — how a system treats slow and fast signals, shaping a loop, safety margins, and the limits no controller can beat.
- **State space and estimation** — describing a system by its state, asking whether inputs can steer it and sensors can see it, placing poles, and estimating what cannot be measured directly.
- **Optimal control** — choosing inputs that make a stated cost small, including standard optimal feedback and control when actuators have limits.
- **Digital control** — what sampling does to a loop when the controller runs on a computer, and turning a design into safe code.
- **Nonlinear systems** — systems whose behaviour changes with size, phase pictures, oscillations that sustain themselves, stability proofs, and designs that cope with nonlinearity.

Along the way come three checkpoint papers, and later a question bank, a problem bank for optimal control, projects and mock exams. These test what you have learned; they are not extra lessons to read first.

By the end you should be able to model a system, predict its response, judge stability and margins, tune or design a controller, and analyse nonlinear behaviour.

## Check your understanding
<!-- bite: f3432358-3487-4a2a-99e0-641ddc0ab153 -->

Try each one before you open the answer.

1. <!-- q: mcq id="e974aec3" -->
   What is the repeating heart of feedback control?

   - [x] Measure, compare with the target, correct, and repeat
   - [ ] Work out one input in advance and never look at the result
   - [ ] Make the model so detailed that feedback is not needed
   - [ ] Correct as hard as possible whenever anything moves

   <details><summary>Answer</summary>

   Measure, compare and correct, repeatedly. That loop is what lets a system cope with disturbances and an imperfect model. Simply applying a planned input without measuring is open-loop control.

   </details>

2. <!-- q: open id="9ec473a9" -->
   In your own words, why can feedback make a system worse as well as better?

   <details><summary>Answer</summary>

   Model answer: feedback corrects based on what is measured, but the correction can be too strong, too weak or too late. Too strong can cause overshoot and swinging, too weak may never reach the target, and delay can turn corrections into a source of instability. Control theory exists to predict and design against those cases.

   </details>

3. <!-- q: gap id="bf75d255" answers="feedback" -->
   The return path that carries a measurement back for comparison with the target is called a ___ loop.

   <details><summary>Answer</summary>

   Feedback. Measure, compare, correct, and repeat.

   </details>

## Before moving on
<!-- bite: b0a21986-4ed8-4e10-aba7-15b83651d68a -->

Done when you can summarise this subject in your own words: what control theory is, why feedback can help or harm, the broad order from modelling to nonlinear systems, and which mathematics you need before the later parts.

**Next:** [[control-theory/01-what-control-theory-is-1|01 — What Control Theory Is 1: The Feedback Loop]] — the feedback loop itself, with the names of its parts.

## Related
<!-- bite: ba00afdb-0e61-42e4-8e7a-6da56f498ed6 -->

- [[control-theory/index|Control Theory]] — the subject index, with the full lesson order, checkpoints, banks and exams.
- [[control-theory/01-what-control-theory-is-1|01 — What Control Theory Is 1: The Feedback Loop]] — [[control-theory/01-what-control-theory-is-1|lesson 01]], where the subject proper begins.

## About this lesson
<!-- bite: 83c74d8c-3a01-4cf1-956b-2ba9be08d8d5 -->

- **Level:** Beginner. It covers what control theory is, the broad route, and the mathematics to have ready.
- **Sources:** the [[control-theory/index|subject index]] and [[control-theory/01-what-control-theory-is-1|lesson 01]]. Read this first, then [[control-theory/01-what-control-theory-is-1|lesson 01]].
