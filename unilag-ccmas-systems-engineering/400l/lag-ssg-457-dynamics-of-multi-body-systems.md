---
id: 84c0a48d-da4f-489f-b851-418363581a9f
kind: guide
---

# LAG-SSG 457: Dynamics of Multi-body Systems

**This page is the contents of LAG-SSG 457: every topic in the course content, the lessons that teach it, and every part of each lesson you read.**

- **Level:** 400 Level, first semester
- **Units:** 3
- **Status:** Elective
- **Option:** Option 1: Multiphysical Systems

## Topics

Read the topics in order. Under each topic is every part you read, in the order the lessons teach it, and each one links straight to it. Where a line says *worked examples*, start at the first one and work through them all.

1. **[[rigid-body-dynamics/07-rigid-bodies-and-the-key-theorems|Kinematics and dynamics of points and rigid bodies]]**
2. **[[robotics/05-rigid-body-transforms|Formulating and parametrising rotations]]**
   - [[robotics/05-rigid-body-transforms#What a rigid body transform is|What a rigid body transform is]]
   - [[robotics/05-rigid-body-transforms#Why this comes first|Why this comes first]]
   - [[robotics/05-rigid-body-transforms#Frames|Frames]]
   - [[robotics/05-rigid-body-transforms#Rotations|Rotations]]
   - [[robotics/05-rigid-body-transforms#Homogeneous transforms|Homogeneous transforms]]
   - [[robotics/05-rigid-body-transforms#Transform trees|Transform trees]]
   - [[robotics/05-rigid-body-transforms#Conventions to pin down|Conventions to pin down]]
   - [[robotics/05-rigid-body-transforms#Debugging transforms|Debugging transforms]]
3. **[[mechatronics/35-robot-dynamics|Equations of motion: Newton-Euler and D'Alembert-Lagrange]]**
   - [[mechatronics/35-robot-dynamics#What dynamics adds|What dynamics adds]]
   - [[mechatronics/35-robot-dynamics#The running example: a one-link arm|The running example: a one-link arm]]
   - [[mechatronics/35-robot-dynamics#The Newton–Euler method|The Newton–Euler method]]
   - [[mechatronics/35-robot-dynamics#The Lagrangian method|The Lagrangian method]]
   - [[mechatronics/35-robot-dynamics#The one-link arm|The one-link arm]]
   - [[mechatronics/35-robot-dynamics#Worked example: the one-link arm's equation|Worked examples]] (2)
   - [[mechatronics/35-robot-dynamics#Making it first order: the state variables|Making it first order: the state variables]]
   - [[mechatronics/35-robot-dynamics#Linearising about the hanging position|Linearising about the hanging position]]
   - [[mechatronics/35-robot-dynamics#The state-space form|The state-space form]]
   - [[mechatronics/35-robot-dynamics#Worked example 2: state-space numbers for a heavier, longer rod|Worked example 2: state-space numbers for a heavier, longer rod]]
   - [[mechatronics/35-robot-dynamics#How good is the linear model?|How good is the linear model?]]
   - [[mechatronics/35-robot-dynamics#The two-link arm, drawn|The two-link arm, drawn]]
   - [[mechatronics/35-robot-dynamics#The two-link arm by Lagrange|The two-link arm by Lagrange]]
   - [[mechatronics/35-robot-dynamics#Worked example 4: evaluating the two-link equations at an instant|Worked example 4: evaluating the two-link equations at an instant]]
   - [[mechatronics/35-robot-dynamics#Torques to hold a load: τ = JᵀF|Torques to hold a load: τ = JᵀF]]
   - [[mechatronics/35-robot-dynamics#Worked example 3: τ = JᵀF with a zero shoulder (fresh force)|Worked example 3: τ = JᵀF with a zero shoulder (fresh force)]]
   - [[mechatronics/35-robot-dynamics#The appendix code|The appendix code]]
   - [[mechatronics/35-robot-dynamics#Why dynamics is hard in practice|Why dynamics is hard in practice]]
4. **[[mathematics/06-calculus/04-calculus-3/08-calculus-of-variations|Variational principles: Gauss and Hamilton]]**
   - [[mathematics/06-calculus/04-calculus-3/08-calculus-of-variations#What the calculus of variations is|What the calculus of variations is]]
   - [[mathematics/06-calculus/04-calculus-3/08-calculus-of-variations#One nudge, and what it does|One nudge, and what it does]]
   - [[mathematics/06-calculus/04-calculus-3/08-calculus-of-variations#The Euler–Lagrange equation|The Euler–Lagrange equation]]
   - [[mathematics/06-calculus/04-calculus-3/08-calculus-of-variations#Worked example 1: the shortest way|Worked examples]] (3)
   - [[mathematics/06-calculus/04-calculus-3/08-calculus-of-variations#The short form, when there is no x|The short form, when there is no x]]
   - [[mathematics/06-calculus/04-calculus-3/08-calculus-of-variations#Worked example 3: pay for height and for steepness|Worked example 3: pay for height and for steepness]]
   - [[mathematics/06-calculus/04-calculus-3/08-calculus-of-variations#Machines follow it too|Machines follow it too]]
   - [[mathematics/06-calculus/04-calculus-3/08-calculus-of-variations#Worked example 4: a mass on a spring|Worked example 4: a mass on a spring]]
5. **[[rigid-body-dynamics/18-multibody-dynamics-1-kinematic-constraints|Kinematic constraints, quasi-coordinates, holonomic and non-holonomic constraints]]**
6. **[[rigid-body-dynamics/19-multibody-dynamics-2-coordinate-sets|Coordinate sets: minimal, redundant and unconstrained]]**
7. **[[mathematics/07-applied-and-computational/01-numerical-methods/16-ordinary-differential-equations-1|Time integration of ODEs and differential-algebraic equations]]**
   - [[mathematics/07-applied-and-computational/01-numerical-methods/16-ordinary-differential-equations-1#What solving an ODE numerically is|What solving an ODE numerically is]]
   - [[mathematics/07-applied-and-computational/01-numerical-methods/16-ordinary-differential-equations-1#Higher-order ODEs as first-order systems|Higher-order ODEs as first-order systems]]
   - [[mathematics/07-applied-and-computational/01-numerical-methods/16-ordinary-differential-equations-1#Worked example 1: a second-order ODE as a system|Worked example 1: a second-order ODE as a system]]
   - [[mathematics/07-applied-and-computational/01-numerical-methods/16-ordinary-differential-equations-1#Euler's method|Euler's method]]
   - [[mathematics/07-applied-and-computational/01-numerical-methods/16-ordinary-differential-equations-1#Worked example 2: three Euler steps|Worked examples]] (2)
   - [[mathematics/07-applied-and-computational/01-numerical-methods/16-ordinary-differential-equations-1#Runge–Kutta|Runge–Kutta]]
   - [[mathematics/07-applied-and-computational/01-numerical-methods/16-ordinary-differential-equations-1#Worked example 4: one RK4 step|Worked example 4: one RK4 step]]
   - [[mathematics/07-applied-and-computational/01-numerical-methods/16-ordinary-differential-equations-1#Adaptive step size|Adaptive step size]]
   - [[mathematics/07-applied-and-computational/01-numerical-methods/16-ordinary-differential-equations-1#Worked example 5: resizing the step|Worked example 5: resizing the step]]
   - [[mathematics/07-applied-and-computational/01-numerical-methods/16-ordinary-differential-equations-2#What stiffness is|What stiffness is]]
   - [[mathematics/07-applied-and-computational/01-numerical-methods/16-ordinary-differential-equations-2#Why explicit methods fail on stiff problems|Why explicit methods fail on stiff problems]]
   - [[mathematics/07-applied-and-computational/01-numerical-methods/16-ordinary-differential-equations-2#Worked example 1: Euler above its limit|Worked examples]] (2)
   - [[mathematics/07-applied-and-computational/01-numerical-methods/16-ordinary-differential-equations-2#Spotting stiffness|Spotting stiffness]]
   - [[mathematics/07-applied-and-computational/01-numerical-methods/16-ordinary-differential-equations-2#Worked example 3: spotting stiffness|Worked example 3: spotting stiffness]]
   - [[mathematics/07-applied-and-computational/01-numerical-methods/16-ordinary-differential-equations-2#The stiff solvers|The stiff solvers]]
   - [[mathematics/07-applied-and-computational/01-numerical-methods/16-ordinary-differential-equations-2#Structure-preserving methods|Structure-preserving methods]]
   - [[mathematics/07-applied-and-computational/01-numerical-methods/16-ordinary-differential-equations-2#Worked example 4: one Verlet step, and the energy|Worked example 4: one Verlet step, and the energy]]
   - [[mathematics/07-applied-and-computational/01-numerical-methods/16-ordinary-differential-equations-2#Boundary value problems|Boundary value problems]]
   - [[mathematics/07-applied-and-computational/01-numerical-methods/16-ordinary-differential-equations-2#Worked example 5: shooting by hand|Worked example 5: shooting by hand]]
8. **[[rigid-body-dynamics/20-multibody-dynamics-3-flexible-bodies|Flexible bodies: the floating frame of reference, beam models and ANCF]]**
9. **[[rigid-body-dynamics/21-multibody-dynamics-4-solving-big-problems|Multi-field, smooth and non-smooth problems; software and parallelisation]]**
10. **[[rigid-body-dynamics/22-multibody-dynamics-5-applications|Applications: helicopters, landing gear and aerodynamic control surfaces]]**

## About this page

The details come from the University of Lagos Department of Systems Engineering student handbook for the B.Eng. Systems Engineering programme (2024–2026), which follows the CCMAS curriculum. Where one line of the course content named several topics, they are split or grouped so each line stands alone, and the topics are listed in the order you learn them. A topic whose lesson isn't written yet opens its Coming soon page.

Back to [[unilag-ccmas-systems-engineering/index|all courses]].
