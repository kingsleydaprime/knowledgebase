---
id: acb77ce4-0440-4666-8d68-039fc0e3668d
kind: guide
---

# SSG 533: Computational Methods I

**This page is the contents of SSG 533: every topic in the course outline, the lessons that teach it, and every part of each lesson you read.**

- **Level:** 500 Level, first semester
- **Units:** 3 (The level table gives 3 units; the course outline gives 2.)
- **Status:** Elective (Engineering Analysis, Mechanics and Control)

## Topics

Read the topics in order. Under each topic is every part you read, in the order the lessons teach it, and each one links straight to it. Where a line says *worked examples*, start at the first one and work through them all.

1. **[[continuum-mechanics/19-computational-methods-and-fem|The finite element method]]**
   - [[continuum-mechanics/19-computational-methods-and-fem#Why numerical methods|Why numerical methods]]
   - [[continuum-mechanics/19-computational-methods-and-fem#The finite element method|The finite element method]]
   - [[continuum-mechanics/19-computational-methods-and-fem#The finite element method: pieces, then one big system|The finite element method: pieces, then one big system]]
   - [[continuum-mechanics/19-computational-methods-and-fem#Worked example 1: two elements by hand|Worked example 1: two elements by hand]]
   - [[continuum-mechanics/19-computational-methods-and-fem#Elements|Elements]]
   - [[continuum-mechanics/19-computational-methods-and-fem#The locking family|The locking family]]
   - [[continuum-mechanics/19-computational-methods-and-fem#Verification and validation|Verification and validation]]
   - [[continuum-mechanics/19-computational-methods-and-fem#Verification and validation: is the mesh fine enough?|Verification and validation: is the mesh fine enough?]]
   - [[continuum-mechanics/19-computational-methods-and-fem#Verification and validation: stress that never settles|Verification and validation: stress that never settles]]
   - [[continuum-mechanics/19-computational-methods-and-fem#Worked example 2: refining a hanging rod|Worked example 2: refining a hanging rod]]
   - [[continuum-mechanics/19-computational-methods-and-fem#The other methods|The other methods]]
   - [[continuum-mechanics/19-computational-methods-and-fem#Nonlinear and dynamic solution|Nonlinear and dynamic solution]]
   - [[continuum-mechanics/19-computational-methods-and-fem#Nonlinear and dynamic solution: moving problems|Nonlinear and dynamic solution: moving problems]]
   - [[continuum-mechanics/19-computational-methods-and-fem#Worked example 3: the cost of one small element|Worked example 3: the cost of one small element]]
   - [[continuum-mechanics/19-computational-methods-and-fem#Where results go wrong|Where results go wrong]]
   - [[continuum-mechanics/19-computational-methods-and-fem#Tools|Tools]]
   - [[continuum-mechanics/19-computational-methods-and-fem#The honest note|The honest note]]
2. **[[finite-element-method/02-truss-elements|Truss elements]]**
   - [[finite-element-method/02-truss-elements#What a truss element is|What a truss element is]]
   - [[finite-element-method/02-truss-elements#The stiffness of a bar|The stiffness of a bar]]
   - [[finite-element-method/02-truss-elements#How much of a movement stretches the bar?|How much of a movement stretches the bar?]]
   - [[finite-element-method/02-truss-elements#The matrix of a sloping bar|The matrix of a sloping bar]]
   - [[finite-element-method/02-truss-elements#A truss on one page|A truss on one page]]
   - [[finite-element-method/02-truss-elements#Worked example 1: the matrix of one sloping bar|Worked example 1: the matrix of one sloping bar]]
   - [[finite-element-method/02-truss-elements#Your turn: a flatter bar|Your turn: a flatter bar]]
   - [[finite-element-method/02-truss-elements#Worked example 2: a wall bracket|Worked examples]] (2)
   - [[finite-element-method/02-truss-elements#What a truss element can't tell you|What a truss element can't tell you]]
3. **[[finite-element-method/03-beam-elements|Beam elements]]**
   - [[finite-element-method/03-beam-elements#What a beam element is|What a beam element is]]
   - [[finite-element-method/03-beam-elements#The stiffness matrix of one beam element|The stiffness matrix of one beam element]]
   - [[finite-element-method/03-beam-elements#A beam on one page|A beam on one page]]
   - [[finite-element-method/03-beam-elements#Worked example 1: the stiffness matrix of one beam|Worked example 1: the stiffness matrix of one beam]]
   - [[finite-element-method/03-beam-elements#Your turn: a shorter beam|Your turn: a shorter beam]]
   - [[finite-element-method/03-beam-elements#Worked example 2: a cantilever with a tip load|Worked examples]] (2)
4. **[[finite-element-method/04-rigid-elements-in-an-elastic-environment|Rigid elements in an elastic environment]]**
   - [[finite-element-method/04-rigid-elements-in-an-elastic-environment#What a rigid element is|What a rigid element is]]
   - [[finite-element-method/04-rigid-elements-in-an-elastic-environment#The rule for a rigid element|The rule for a rigid element]]
   - [[finite-element-method/04-rigid-elements-in-an-elastic-environment#Worked example 1: a signboard held by a spring|Worked example 1: a signboard held by a spring]]
   - [[finite-element-method/04-rigid-elements-in-an-elastic-environment#Your turn: a stiffer spring nearer the wall|Your turn: a stiffer spring nearer the wall]]
   - [[finite-element-method/04-rigid-elements-in-an-elastic-environment#Worked example 2: a rigid base on two springs|Worked example 2: a rigid base on two springs]]
5. **[[finite-element-method/05-static-analysis-of-complex-structures|Static analysis of complex structures]]**
   - [[finite-element-method/05-static-analysis-of-complex-structures#What static analysis of a complex structure is|What static analysis of a complex structure is]]
   - [[finite-element-method/05-static-analysis-of-complex-structures#A structure on one page|A structure on one page]]
   - [[finite-element-method/05-static-analysis-of-complex-structures#Worked example 1: a roof truss|Worked examples]] (2)
6. **[[finite-element-method/06-odes-in-a-finite-element-formulation|Systems of ordinary differential equations in a finite element formulation]]**
   - [[finite-element-method/06-odes-in-a-finite-element-formulation#From a fixed answer to a moving one|From a fixed answer to a moving one]]
   - [[finite-element-method/06-odes-in-a-finite-element-formulation#The equation of one element|The equation of one element]]
   - [[finite-element-method/06-odes-in-a-finite-element-formulation#Worked example 1: two masses in a row|Worked example 1: two masses in a row]]
   - [[finite-element-method/06-odes-in-a-finite-element-formulation#Your turn: lighter masses, softer springs|Your turn: lighter masses, softer springs]]
   - [[finite-element-method/06-odes-in-a-finite-element-formulation#Worked example 2: the first-order form|Worked example 2: the first-order form]]
7. **[[finite-element-method/07-dynamic-analysis-of-complex-structures|Dynamic analysis of complex structures]]**
   - [[finite-element-method/07-dynamic-analysis-of-complex-structures#What dynamic analysis is|What dynamic analysis is]]
   - [[finite-element-method/07-dynamic-analysis-of-complex-structures#The free-vibration equation|The free-vibration equation]]
   - [[finite-element-method/07-dynamic-analysis-of-complex-structures#A structure on one page|A structure on one page]]
   - [[finite-element-method/07-dynamic-analysis-of-complex-structures#Worked example 1: natural frequencies and modes of two masses|Worked example 1: natural frequencies and modes of two masses]]
   - [[finite-element-method/07-dynamic-analysis-of-complex-structures#Your turn: stiffer springs|Your turn: stiffer springs]]
   - [[finite-element-method/07-dynamic-analysis-of-complex-structures#Worked example 2: the response from a starting position|Worked example 2: the response from a starting position]]

## Whole papers and mock exams

For timed practice, sit a whole paper closed-book, then mark it with the worked answers.

- [[old-unilag-systems-engineering/500l/ssg-533-mock-exam-1|Mock Exam 1: springs side by side, a hoist on a wall and a generator that must stand level]]
- [[old-unilag-systems-engineering/500l/ssg-533-mock-exam-2|Mock Exam 2: a water tank in the wind, a boy on a barrier and a house with three floors]]
- [[old-unilag-systems-engineering/500l/ssg-533-mock-exam-3|Mock Exam 3: a roof on a roller, a spanner on a beam and a machine with its control box]]

## About this page

The details come from the old UNILAG B.Sc. Systems Engineering curriculum. Where one line of the outline named several topics, each one is listed on its own. The topics are listed in the order you learn them, which is not always the order of the official outline. A topic whose lesson isn't written yet opens its Coming soon page. A topic marked *coming soon* gets its parts listed once its lesson is written. *(Asked in past papers)* is only shown where a question bank has a question on it.

Back to [[old-unilag-systems-engineering/index|all courses]].
