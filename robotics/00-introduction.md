---
id: 3d624e2b-4e1c-4136-b981-a3c3a9aa9496
---

# Introduction to Robotics

**Robotics is building machines that sense the world, decide what to do, and move to do it on their own.**

## Before you start
<!-- bite: c80752d4-0e9f-45a2-8547-2c946fa09ba1 -->

You need programming, and some [[mathematics/04-linear-algebra/index|linear algebra]] — vectors and matrices — plus trigonometry from [[mathematics/03-geometry-trigonometry/index|geometry and trigonometry]]. Notes 01 to 03 need little mathematics; the position-and-movement notes are the mathematical core and build strictly on each other. [[control-theory/index|Control Theory]] covers the theory behind making things move smoothly, and this subject points to it where needed.

By the end of this lesson you can:

1. say what a robot does, in sense–plan–act terms;
2. name the broad groups of the route in order;
3. say why robotics is harder than ordinary software, in your own words.

## What robotics is
<!-- bite: b8c20762-5137-4b82-88f6-7c6fb431f049 -->

Every robot runs a repeating loop: sense the world, plan what to do, act by driving motors, then sense again. This loop, repeated many times a second, is the real structure of robot software, not just a teaching picture.

Robotics is harder than ordinary software because the world will not behave like a program. Sensors give slightly wrong readings. Motors do not move exactly as told. Wheels slip. Timing matters in a way it does not for a web page: a late answer can be a wrong answer. And a mistake that would be a bug report elsewhere can break hardware or injure someone. That is why the subject spends so much time on position, movement, estimation under uncertainty, planning, and safety — the geometry of where things are, the forces behind motion, and honest methods for combining imperfect readings.

No robot in this subject is a single trick. A working robot needs sensing, actuation, a model of its own shape, a way to decide movements, a way to estimate where it is, and software that meets its deadlines and stops safely when something fails. The route below is the order in which those needs appear.

## Think of it like this
<!-- bite: 24e7e62e-a510-4a84-a999-9456f8a333db -->

Think of a robot vacuum. It feels for walls and obstacles, works out which parts of the room it has not cleaned, drives toward them, feels again, and revises its plan. A factory arm does the same kind of thing faster and more precisely: sense where a part is, work out how its joints must bend to reach it, and move.

**Where the analogy stops working.** A good worker can improvise when a measurement looks wrong. A robot only has the readings, models and rules it was given. If a sensor is wrong, a wheel slips, or a coordinate frame is mixed up, the robot cannot "know" in the human sense — it will act confidently on bad information. Much of robotics is coping with that gap.

## What you'll learn in this subject
<!-- bite: d124e18f-b5f4-4c63-8445-e30c9e786f08 -->

Read the lessons in order; some are still coming soon.

- **The basics** — what robotics actually is and the sense–plan–act loop; sensors and perception; actuators, gears, motor drivers and power; and, coming soon, robot manufacturers and kits.
- **Position and movement** — rigid-body transforms and coordinate frames; forward kinematics; Jacobians and singularities; inverse kinematics; dynamics; and, coming soon, kinematic calibration.
- **Making it move** — robot control in layers, planning smooth movements, what goes wrong on real hardware, and finding paths around obstacles; the human-operator note is still coming soon.
- **Knowing where you are** — state estimation and filtering, combining readings instead of trusting wheel counts alone; localisation and building a map while exploring.
- **Building it properly** — the standard robot software framework and what not to write yourself; safety, real-time deadlines, and stopping safely when something fails.

After the notes comes practice built around making something move, starting cheaply and simulating before risking hardware. Treat those practice suggestions as the point where the notes earn their keep: robotics is only trusted once something has actually moved.

By the end you should be able to explain the loop, choose sensors and motors sensibly, describe positions and orientations without mixing frames, work out hand positions both ways, control motors and plan paths, estimate position from combined readings, and use the standard robot software framework with safety in mind.

Study route: read in order. Do not jump straight to the mathematics without the basics; the later notes assume the vocabulary and pictures built earlier.

## Check your understanding
<!-- bite: 6c4132f3-69dc-4fdb-b2d7-74bc38bd6e71 -->

Try each one before you open the answer.

1. <!-- q: mcq id="e2fe4bcc" -->
   Which sequence describes the loop every robot runs?

   - [x] Sense, plan, act, then sense again
   - [ ] Plan once, act once, and never measure again
   - [ ] Act, then hope the world cooperates
   - [ ] Sense only when a human asks for a report

   <details><summary>Answer</summary>

   Sense, plan and act, repeated. The world moves, models are imperfect, and the last action rarely happened exactly as commanded, so the loop runs continuously.

   </details>

2. <!-- q: open id="7465fe44" -->
   In your own words, why is robotics harder than ordinary software?

   <details><summary>Answer</summary>

   Model answer: the state of the world is measured noisily rather than written by the program, motors and wheels do not move exactly as told, timing is part of correctness, and failures happen in physical space where they can break things or injure people. Uncertainty and safety are therefore central, not details.

   </details>

3. <!-- q: gap id="ad77b2bb" answers="sense" -->
   A robot ___s the world, plans what to do, and acts by driving its motors.

   <details><summary>Answer</summary>

   Senses. Sense, plan, act — repeated many times a second.

   </details>

## Before moving on
<!-- bite: 94c49da4-9104-4126-9611-47ceaca4b139 -->

Done when you can summarise this subject in your own words: what a robot does in the sense–plan–act loop, why the real world makes that hard, and the broad order from basics to building it properly.

**Next:** [[robotics/01-what-robotics-actually-is|What Robotics Actually Is]] — the loop itself, and why this is harder than software.

## Related
<!-- bite: 7f3fd108-b412-4c59-863f-7b615809db98 -->

- [[robotics/index|Robotics]] — the subject index, with the full route and which notes are coming soon.
- [[robotics/01-what-robotics-actually-is|What Robotics Actually Is]] — [[robotics/01-what-robotics-actually-is|lesson 01]], where the subject proper begins.

## About this lesson
<!-- bite: 42a0e1c0-d0d0-4e65-961d-acdaf57c67e5 -->

- **Level:** Beginner. It covers what robotics is, the route groups, and the preparation needed.
- **Sources:** the [[robotics/index|subject index]] and [[robotics/01-what-robotics-actually-is|lesson 01]]. Read this first, then [[robotics/01-what-robotics-actually-is|lesson 01]].
