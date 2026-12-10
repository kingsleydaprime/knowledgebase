---
id: 1df1ca05-0a2a-4c2b-b24d-80c1cedbe7d3
kind: guide
---

# SSG 523: Computational Methods II

**This page lists every topic in SSG 523's course outline, and each topic links to the lesson that teaches it.**

Below the list, each topic has its own section: the sub-topics it is made of, each linked straight to the part of the lesson that teaches it, and the past exam questions on it with worked answers.

- **Level:** 500 Level, second semester
- **Units:** 3 (The level table gives 3 units; the course outline gives 2.)
- **Status:** Elective (Engineering Analysis, Mechanics and Control)

## Topics

1. [[engineering-design-and-prototyping/20-cad-and-simulation|Solid modelling]]
2. [[continuum-mechanics/13-computational-methods-and-fem|Finite element analysis of 1D, 2D and 3D structures]]
3. [[finite-element-method/08-fea-of-heat-transfer|Finite element analysis of heat transfer]]
4. [[continuum-mechanics/11-viscous-fluids-and-navier-stokes|Finite element analysis of fluids]]
5. [[computer-graphics/38-comsol-ink-jet-breakup|Using finite element software]]

## Solid modelling

What this topic is made of, in the order the lessons teach it. *(Asked in past papers)* marks the parts the question bank has questions on.

- **[[engineering-design-and-prototyping/20-cad-and-simulation#Parametric, feature-based modelling|Parametric, feature-based modelling]]**: A part is built from features such as extrudes and holes, each driven by dimensions you can change later.
- **[[engineering-design-and-prototyping/20-cad-and-simulation#Assemblies and outputs|Assemblies and outputs]]**: Parts are joined into assemblies, and the model gives drawings, files for making the part and inputs for simulation.

Quick checks at the end of each lesson: [[engineering-design-and-prototyping/20-cad-and-simulation#Check your understanding|CAD and Simulation]].

## Finite element analysis of 1D, 2D and 3D structures

What this topic is made of, in the order the lessons teach it. *(Asked in past papers)* marks the parts the question bank has questions on.

- **[[continuum-mechanics/13-computational-methods-and-fem#Why numerical methods|Why numerical methods]]**: Real shapes and loads are too complicated to solve by hand, so the equations are solved approximately on a computer.
- **[[continuum-mechanics/13-computational-methods-and-fem#The finite element method|The finite element method]]**: FEM splits a body into small elements, writes simple equations for each and solves them all together.
- **[[continuum-mechanics/13-computational-methods-and-fem#Elements|Elements]]**: Bars, beams, shells and solids are element types, each suited to a different shape.
- **[[continuum-mechanics/13-computational-methods-and-fem#Verification and validation|Verification and validation]]**: Verification checks the equations are solved right; validation checks they are the right equations.
- **[[continuum-mechanics/13-computational-methods-and-fem#Where results go wrong|Where results go wrong]]**: Bad meshes, wrong boundary conditions and singular corners are the usual causes of wrong answers.

## Finite element analysis of fluids

What this topic is made of, in the order the lessons teach it. *(Asked in past papers)* marks the parts the question bank has questions on.

- **[[continuum-mechanics/11-viscous-fluids-and-navier-stokes#The Navier–Stokes equations|The Navier–Stokes equations]]**: The Navier–Stokes equations are Newton's second law for a flowing fluid.
- **[[continuum-mechanics/11-viscous-fluids-and-navier-stokes#The Reynolds number|The Reynolds number]]**: The Reynolds number compares inertia with viscosity and tells you whether flow is smooth or turbulent.
- **[[continuum-mechanics/11-viscous-fluids-and-navier-stokes#Boundary layers|Boundary layers]]**: Near a wall the fluid slows to zero, in a thin layer where most of the friction happens.
- **[[continuum-mechanics/11-viscous-fluids-and-navier-stokes#Computational fluid dynamics|Computational fluid dynamics]]**: CFD solves the flow equations on a mesh, the fluid version of finite element analysis.

## Using finite element software

What this topic is made of, in the order the lessons teach it. *(Asked in past papers)* marks the parts the question bank has questions on.

- **[[computer-graphics/38-comsol-ink-jet-breakup#What this model is|What the ink-jet model is]]** *(asked in past papers)*: A COMSOL model of a liquid jet breaking into droplets, the worked example for multiphysics software.
- **[[computer-graphics/38-comsol-ink-jet-breakup#2. The step-by-step model build (the answer to write)|The step-by-step model build]]** *(asked in past papers)*: Geometry, physics, equations, materials, boundary and initial conditions, mesh, study, then checking the results.
- **[[computer-graphics/38-comsol-ink-jet-breakup#The model build, step 4: the governing equations|The governing equations]]** *(asked in past papers)*: The flow is described by the Navier–Stokes equations plus an equation that tracks where the liquid ends and the air begins.
- **[[computer-graphics/38-comsol-ink-jet-breakup#The model build, steps 10–12: calibrate, post-process and validate|Mesh, study and validation]]** *(asked in past papers)*: The model is calibrated, its results plotted, and then compared with real measurements.

Past questions, with worked answers:

- [[computer-graphics/mock-exam-1#Question 3|2025/26 exam Q3: numerical modelling of ink-jet printing]]

Quick checks at the end of each lesson: [[computer-graphics/38-comsol-ink-jet-breakup#Check your understanding|COMSOL: Modelling Ink Jet Breakup]].

## About this page

The details come from the old UNILAG B.Sc. Systems Engineering curriculum. Where one line of the outline named several topics, each one is listed on its own. The topics are listed in the order you learn them, which is not always the order of the official outline. A topic marked *not written yet* has no lesson in the vault yet. The sub-topics under each topic come from its lessons; a topic whose lesson is still *Coming soon* gets its sub-topics once the lesson is written. *(Asked in past papers)* is only shown where a question bank has a question on it.

Back to [[old-unilag-systems-engineering/index|all courses]].
