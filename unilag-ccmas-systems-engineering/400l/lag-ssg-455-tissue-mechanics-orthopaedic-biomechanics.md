---
id: 56bacaa7-17eb-4111-9381-1c5303876864
kind: guide
---

# LAG-SSG 455: Tissue Mechanics & Orthopaedic Biomechanics

**This page is the contents of LAG-SSG 455: every topic in the course content, the lessons that teach it, and every part of each lesson you read.**

- **Level:** 400 Level, first semester
- **Units:** 3
- **Status:** Elective
- **Option:** Option 1: Multiphysical Systems

## Topics

Read the topics in order. Under each topic is every part you read, in the order the lessons teach it, and each one links straight to it. Where a line says *worked examples*, start at the first one and work through them all.

1. **[[biomechanics/01-cells|The structure and function of cells; the hierarchy of tissues]]**
2. **[[biomechanics/05-musculoskeletal-anatomy|Musculoskeletal anatomy; muscle and joint loads]]**
3. **[[biomechanics/07-muscle-mechanics|Muscle mechanics and mechanical models of tissue]]**
4. **[[continuum-mechanics/16-finite-deformation|Large deformation kinematics and sources of non-linearity]]**
   - [[continuum-mechanics/16-finite-deformation#What finite deformation is|What finite deformation is]]
   - [[continuum-mechanics/16-finite-deformation#When you need it|When you need it]]
   - [[continuum-mechanics/16-finite-deformation#Worked example 1: strain from turning|Worked example 1: strain from turning]]
   - [[continuum-mechanics/16-finite-deformation#The three nonlinearities|The three nonlinearities]]
   - [[continuum-mechanics/16-finite-deformation#Total vs updated Lagrangian|Total vs updated Lagrangian]]
   - [[continuum-mechanics/16-finite-deformation#Hyperelasticity|Hyperelasticity]]
   - [[continuum-mechanics/16-finite-deformation#Hyperelasticity: the simple models|Hyperelasticity: the simple models]]
   - [[continuum-mechanics/16-finite-deformation#Hyperelasticity: models for bigger stretch|Hyperelasticity: models for bigger stretch]]
   - [[continuum-mechanics/16-finite-deformation#Hyperelasticity: keeping the volume|Hyperelasticity: keeping the volume]]
   - [[continuum-mechanics/16-finite-deformation#Worked example 2: a rubber band at twice its length|Worked example 2: a rubber band at twice its length]]
   - [[continuum-mechanics/16-finite-deformation#Fitting hyperelastic parameters|Fitting hyperelastic parameters]]
   - [[continuum-mechanics/16-finite-deformation#Objective rates|Objective rates]]
   - [[continuum-mechanics/16-finite-deformation#Worked example 3: the stress that turns back|Worked example 3: the stress that turns back]]
   - [[continuum-mechanics/16-finite-deformation#Numerical solution|Numerical solution]]
   - [[continuum-mechanics/16-finite-deformation#Numerical solution: when it won't converge|Numerical solution: when it won't converge]]
   - [[continuum-mechanics/16-finite-deformation#Worked example 4: Newton's method by hand|Worked example 4: Newton's method by hand]]
   - [[continuum-mechanics/16-finite-deformation#The honest summary|The honest summary]]
5. **[[continuum-mechanics/12-conservation-laws|Conservation of mass, momentum and energy; the governing equations]]**
   - [[continuum-mechanics/12-conservation-laws#What a conservation law is|What a conservation law is]]
   - [[continuum-mechanics/12-conservation-laws#The pattern|The pattern]]
   - [[continuum-mechanics/12-conservation-laws#The pattern: two tools it needs|The pattern: two tools it needs]]
   - [[continuum-mechanics/12-conservation-laws#1. Conservation of mass|1. Conservation of mass]]
   - [[continuum-mechanics/12-conservation-laws#1. Conservation of mass: when the volume can't change|1. Conservation of mass: when the volume can't change]]
   - [[continuum-mechanics/12-conservation-laws#Worked example 1: does this flow keep its volume?|Worked example 1: does this flow keep its volume?]]
   - [[continuum-mechanics/12-conservation-laws#2. Balance of linear momentum|2. Balance of linear momentum]]
   - [[continuum-mechanics/12-conservation-laws#2. Balance of linear momentum: what it turns into|2. Balance of linear momentum: what it turns into]]
   - [[continuum-mechanics/12-conservation-laws#Worked example 2: the pressure in still water|Worked example 2: the pressure in still water]]
   - [[continuum-mechanics/12-conservation-laws#3. Balance of angular momentum|3. Balance of angular momentum]]
   - [[continuum-mechanics/12-conservation-laws#4. Conservation of energy|4. Conservation of energy]]
   - [[continuum-mechanics/12-conservation-laws#4. Conservation of energy: when you need it|4. Conservation of energy: when you need it]]
   - [[continuum-mechanics/12-conservation-laws#Worked example 3: oil that heats itself|Worked example 3: oil that heats itself]]
   - [[continuum-mechanics/12-conservation-laws#The second law|The second law]]
   - [[continuum-mechanics/12-conservation-laws#Counting: why the system is underdetermined|Counting: why the system is underdetermined]]
   - [[continuum-mechanics/12-conservation-laws#Counting: the six missing equations|Counting: the six missing equations]]
   - [[continuum-mechanics/12-conservation-laws#Boundary and initial conditions|Boundary and initial conditions]]
6. **[[continuum-mechanics/13-constitutive-models|Constitutive models, material symmetry and anisotropy]]**
   - [[continuum-mechanics/13-constitutive-models#What a constitutive model is|What a constitutive model is]]
   - [[continuum-mechanics/13-constitutive-models#The closure problem|The closure problem]]
   - [[continuum-mechanics/13-constitutive-models#The rules a model must obey|The rules a model must obey]]
   - [[continuum-mechanics/13-constitutive-models#The rules: what objectivity forbids|The rules: what objectivity forbids]]
   - [[continuum-mechanics/13-constitutive-models#The rules: the second law, and local action|The rules: the second law, and local action]]
   - [[continuum-mechanics/13-constitutive-models#The rules: symmetry|The rules: symmetry]]
   - [[continuum-mechanics/13-constitutive-models#The classification|The classification]]
   - [[continuum-mechanics/13-constitutive-models#Elasticity|Elasticity]]
   - [[continuum-mechanics/13-constitutive-models#Viscosity|Viscosity]]
   - [[continuum-mechanics/13-constitutive-models#Worked example 1: paint on a brush|Worked example 1: paint on a brush]]
   - [[continuum-mechanics/13-constitutive-models#Plasticity|Plasticity]]
   - [[continuum-mechanics/13-constitutive-models#Plasticity: hardening|Plasticity: hardening]]
   - [[continuum-mechanics/13-constitutive-models#Plasticity: the part that stays|Plasticity: the part that stays]]
   - [[continuum-mechanics/13-constitutive-models#Worked example 2: what springs back and what stays|Worked example 2: what springs back and what stays]]
   - [[continuum-mechanics/13-constitutive-models#Viscoelasticity|Viscoelasticity]]
   - [[continuum-mechanics/13-constitutive-models#Worked example 3: stress that fades|Worked example 3: stress that fades]]
   - [[continuum-mechanics/13-constitutive-models#Getting the parameters|Getting the parameters]]
   - [[continuum-mechanics/13-constitutive-models#The practical advice|The practical advice]]
7. **[[biomechanics/09-biomaterials|Biomaterials, tissue replacement and fracture fixation]]**

## About this page

The details come from the University of Lagos Department of Systems Engineering student handbook for the B.Eng. Systems Engineering programme (2024–2026), which follows the CCMAS curriculum. Where one line of the course content named several topics, they are split or grouped so each line stands alone, and the topics are listed in the order you learn them. A topic whose lesson isn't written yet opens its Coming soon page.

Back to [[unilag-ccmas-systems-engineering/index|all courses]].
