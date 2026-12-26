# Continuum Mechanics

## What continuum mechanics is

**Continuum mechanics is the maths of how materials stretch, bend, break and flow: solids like steel and bone, and fluids like water and air.**

Everything is made of atoms, but a spoonful of water has around 10²³ of them, far too many to track one by one. So engineers pretend the material is smooth and continuous, like jelly with no gaps, and use calculus to describe how it moves when pushed or pulled. That one simplification works astonishingly well, and it's the theory behind designing bridges and aircraft, predicting how blood flows, shaping metal in factories, and every physics simulation in films and games.

A surprising fact makes the subject tidy: **solids and fluids follow the same laws.** The only difference is how they respond. A solid resists *how far* you've deformed it (bend a ruler and it springs back), while a fluid resists *how fast* you're deforming it (stir honey slowly and it's easy; quickly and it fights you).

## What you'll be able to do

By the end you will be able to:
- describe how a material deforms, and measure stretching and twisting properly;
- describe the forces inside a material (stress), and why you can never measure stress directly;
- write the basic laws every material obeys: conservation of mass, momentum and energy;
- calculate how beams bend and twist, and when columns buckle;
- explain how fluids flow, and where turbulence comes from;
- predict when a material will fail, including from repeated loading (fatigue);
- explain how simulation software solves these problems, and how its answers can mislead.

## Where to start

**Before you start:** [[mathematics/06-calculus/04-calculus-3/01-partial-derivatives|multivariable calculus]] and [[mathematics/04-linear-algebra/index|linear algebra]], especially matrices and eigenvalues. This is a university engineering subject, and it's maths-heavy.

Notes 01–13 are the foundation and build strictly on each other. Notes 14 onwards are applications you can read as needed.

### The foundation

1. [[continuum-mechanics/01-what-continuum-mechanics-is|What Continuum Mechanics Is]]: treating materials as smooth, when that breaks down, and why solids and fluids are one theory.
2. The language, in three parts:
   - [[continuum-mechanics/02-index-notation-and-tensors-1|Index Notation and Tensors 1]]: the shorthand the subject is written in.
   - [[continuum-mechanics/02-index-notation-and-tensors-2|Index Notation and Tensors 2]]: the three ways to multiply vectors, and what changes when you turn the axes.
   - [[continuum-mechanics/02-index-notation-and-tensors-3|Index Notation and Tensors 3]]: what a tensor is, a way of describing quantities that change with direction, like stress.
3. [[continuum-mechanics/03-index-notation-by-hand|Index Notation by Hand]]: the summation rules, the Kronecker delta and the alternating symbol, with proofs such as BAC–CAB.
4. [[continuum-mechanics/04-dyads-components-and-decompositions|Dyads, Components and Decompositions]]: dyads, chains of dyads, symmetric, skew, spherical and deviatoric parts, and the vector cross.
5. [[continuum-mechanics/05-invariants-eigenvalues-and-orthogonal-tensors|Invariants, Eigenvalues and Orthogonal Tensors]]: principal invariants, principal stresses, Cayley–Hamilton and rotations.
6. [[continuum-mechanics/06-differentiating-tensor-functions|Differentiating Tensor Functions]]: the Gateaux differential, and the derivatives of the trace and the invariants.
7. [[continuum-mechanics/07-field-identities-in-index-notation|Field Identities in Index Notation]]: grad, div and curl in index notation, and proofs of product identities.
8. [[continuum-mechanics/08-kinematics-of-deformation|Kinematics of Deformation]]: describing how every point of a material moves, by following the material or by watching fixed points in space.
9. [[continuum-mechanics/09-strain-measures|Strain Measures]]: measuring how much a material is stretched or twisted, and why the simple measure fails when things rotate.
10. [[continuum-mechanics/10-kinematics-and-strain-by-hand|Kinematics and Strain by Hand]]: inverting a motion, displacement, F, C and E, polar decomposition and the velocity gradient.
11. [[continuum-mechanics/11-stress|Stress]]: the forces inside a material, and the directions where they are largest.
12. [[continuum-mechanics/12-conservation-laws|Conservation Laws]]: the laws every material obeys, and why they're deliberately not enough on their own.
13. [[continuum-mechanics/13-constitutive-models|Constitutive Models]]: the missing piece: how a particular material responds. This is where most of the uncertainty lives.

### Applications

14. [[continuum-mechanics/14-linear-elasticity|Linear Elasticity]]: materials that spring back, like steel under normal loads, and why stress gathers around holes and corners.
15. [[continuum-mechanics/15-beams-and-structures|Beams and Structures]]: bending, twisting and buckling. The engineering you'd actually do.
16. [[continuum-mechanics/16-finite-deformation|Finite Deformation]]: large stretches, like rubber, where the simple methods stop working.
17. [[continuum-mechanics/17-viscous-fluids-and-navier-stokes|Viscous Fluids and Navier–Stokes]]: the equations of fluid flow, the thin layer next to surfaces, and where turbulence comes from.
18. [[continuum-mechanics/18-failure-and-yield|Failure and Yield]]: predicting when a material gives way, and why most real failures come from repeated loading.
19. [[continuum-mechanics/19-computational-methods-and-fem|Computational Methods and FEM]]: how simulation software solves these problems, and how a believable result can still be wrong.
20. [[continuum-mechanics/20-conservation-laws-for-a-control-volume|Conservation Laws for a Control Volume]]: mass, momentum and energy balances for a fixed region that material flows through.
21. [[continuum-mechanics/21-material-and-spatial-time-derivatives|Material and Spatial Time Derivatives]]: rates and slopes seen from a fixed place and from a moving particle, and why a steady flow can still speed up.
22. [[continuum-mechanics/22-simplifying-by-symmetry|Simplifying by Symmetry]]: solving half a problem, or a quarter, and when that misleads you.
23. [[continuum-mechanics/23-thermal-stress-and-strain|Thermal Stress and Strain]]: stress that comes from heat when a part has no room to grow.
24. [[continuum-mechanics/24-plasticity-and-rheology|Plasticity and Rheology]]: shapes that change for good, beams that turn into hinges, toothpaste and creep.
25. [[continuum-mechanics/25-simple-anisotropic-materials|Simple Anisotropic Materials]]: wood, carbon fibre and other materials that are stronger one way than another.

## Practice

- [[continuum-mechanics/projects|Projects]]: hands-on tasks with a clear "done when".

## Test yourself

- [[continuum-mechanics/ssg-431-question-bank|SSG 431 question bank]]: the 2025/26 paper and Class Assignment 2, with model answers.

The 3 mock exams are on the course page, [[old-unilag-systems-engineering/500l/ssg-526-mechanics-of-the-continua|SSG 526 Mechanics of the Continua]], because they follow that course's paper.

## Key ideas to remember

1. **The laws every material obeys are certain; the model of a particular material is a guess.** That's where large errors come from. → [[continuum-mechanics/13-constitutive-models|13]]
2. **The simple stretching formulas break when things rotate a lot,** even if they barely stretch. → [[continuum-mechanics/09-strain-measures|09]]
3. **All steel is about equally stiff, whatever the grade.** If a part bends too much, change its shape, not its alloy. → [[continuum-mechanics/14-linear-elasticity|14]]
4. **Make a beam twice as deep and it gets eight times stiffer.** Depth is the most powerful choice in structural design. → [[continuum-mechanics/15-beams-and-structures|15]]
5. **You can't measure stress directly.** You measure stretch or force and work stress out through a model. → [[continuum-mechanics/11-stress|11]]
6. **Most real failures come from repeated loading (fatigue),** which a one-off strength check doesn't catch. → [[continuum-mechanics/18-failure-and-yield|18]]

## Related

- [[mathematics/07-applied-and-computational/01-numerical-methods/index|Numerical Methods]]: how the equations are solved on a computer.
- [[robotics/index|Robotics]]: flexible structures and soft robots.
- [[computer-graphics/index|Computer Graphics]]: simulating cloth, jelly and water.

---

## About this course

- **Size:** 25 lessons. Lesson 02 has three parts.
- **Where it came from:** reference sources, not engineering practice. In a physical field that matters more than in software: a believable-looking result can still be wrong.
- **Not covered yet:** tensor calculus in curved coordinates (needed for shells).
