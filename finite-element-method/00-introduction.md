---
id: a4bd2757-72fe-4b44-8c52-2146fa08faab
---

# Introduction to Finite Element Method

**The finite element method is solving for stresses, movements or temperatures in a complex part by splitting it into many small simple pieces and solving them together.**

## Before you start
<!-- bite: 585fbe7e-1051-4129-bc32-865c5cee5b5c -->

The preparation is modest: be comfortable with understanding a complicated shape part by part, and following steps in order. If you have spent time with [[continuum-mechanics/index|Continuum Mechanics]], that neighbour subject may help, but it is not required here.

By the end of this lesson you can:

- say what the finite element method does, in one plain sentence;
- name the small pieces and the points where they join;
- describe the order of the lessons, from simple elements to larger, time-varying and heated problems.

## What the finite element method is
<!-- bite: 613fef0a-6c76-4109-a65f-5a0ab0522d91 -->

It gives three kinds of answer — stresses, movements and temperatures — and the lessons visit each kind.

The opening lesson introduces elements, nodes, the stiffness matrix and the steps of every analysis. Elements are the small pieces and nodes are where they join. Truss and beam elements follow, each with its stiffness matrix. Later lessons assemble larger structures under steady loads, recast time-varying problems as systems of ordinary differential equations, study vibration, and take up temperature fields.

## Think of it like this
<!-- bite: 770fabfe-cbae-4342-a758-3f35a1db108e -->

Think of a mosaic on a wall. Viewed from across the room it looks like one smooth picture, but up close it is many small tiles, each simple, joined edge to edge. You understand the whole picture better by looking at the tiles and how they meet than by staring at the surface as if it were seamless.

Where the analogy stops working is that tiles in a mosaic mostly sit still, while the pieces in this method must be solved together so that movements, stresses or temperatures agree where they join. The joining is the work, not just the cutting. This subject teaches that joining step by step, starting with the simplest elements.

## What you'll learn in this subject
<!-- bite: 2db66052-68cd-466e-b6cc-b91d933a1974 -->

Simple elements come before assembled structures, and steady problems before time-varying ones.

1. **What the Finite Element Method Is** — elements, nodes, the stiffness matrix and the steps of every analysis.
2. **Truss Elements** — the bar element and solving a truss by hand.
3. **Beam Elements** (coming soon) — the beam element and its stiffness matrix.
4. **Rigid Elements in an Elastic Environment** (coming soon) — modelling stiff parts joined to flexible ones.
5. **Static Analysis of Complex Structures** (coming soon) — assembling and solving a large structure under steady loads.
6. **Systems of ODEs in a Finite Element Formulation** (coming soon) — how time-varying problems become a system of ordinary differential equations.
7. **Dynamic Analysis of Complex Structures** (coming soon) — vibration, natural frequencies and response over time.
8. **Finite Element Analysis of Heat Transfer** (coming soon) — temperature fields by finite elements.
9. **NASTRAN** — giving a truss to a real finite element program, and checking what it says. It needs only lessons 01 and 02.

The route goes from the steps of every analysis, through simple elements solved by hand, to large, moving and heated problems.

## Check your understanding
<!-- bite: 03581859-a615-417d-9a9e-52a399abb3ff -->

Try each one before you open the answer.

1. <!-- q: mcq id="1a02a729" -->
   An engineer splits a complex part into many small simple pieces, solves them together, and reads off stresses, movements or temperatures. Which method is described?

   - [x] The finite element method, because it solves the pieces of a complex part together
   - [ ] Time study, because it times a job
   - [ ] Forecasting, because it predicts future demand

   <details><summary>Answer</summary>

   The finite element method. It is splitting a complex part into small pieces and solving them together.

   </details>

2. <!-- q: gap id="f11a5dd3" answers="nodes" -->
   The small pieces are called elements, and the points where they join are called ___.

   <details><summary>Answer</summary>

   Nodes. The answers are found at the nodes.

   </details>

3. <!-- q: open id="c5a1f27e" -->
   A car body has no simple formula for its stresses. In your own words, how does the finite element method still find them?

   <details><summary>Answer</summary>

   It cuts the body into many small pieces, each simple enough to have an easy equation. The pieces are joined at nodes, and all the equations are solved together, so the movements agree where the pieces meet.

   </details>

## Before moving on
<!-- bite: c1a699a9-284e-4eb9-8729-6ef7f6e7add3 -->

Done when you can summarise, in your own words, what the method does, and say what elements and nodes are.

**Next:** [[finite-element-method/01-what-the-finite-element-method-is|01 — What the Finite Element Method Is]] — because every element type uses the same steps, and springs are the easiest place to learn them.

## Related
<!-- bite: b229335d-5b7d-4389-8aff-8685d71bf462 -->

- [[finite-element-method/index|Finite Element Method]] — the subject and all its lessons.
- [[finite-element-method/01-what-the-finite-element-method-is|01 — What the Finite Element Method Is]] — the first lesson after this introduction.

## About this lesson
<!-- bite: c09f43f3-3c86-45af-a31f-67800564af96 -->

**Level:** Beginner. **Covers:** what the finite element method is, the route through the nine lessons, and what to read first. **Sources:** the Finite Element Method subject index, planned on 2026-12-05 from the SSG 533 outline in the [[old-unilag-systems-engineering/index|Old UNILAG Systems Engineering]] course guide, and lesson 01 in this subject.
