---
id: 648d0cb0-93aa-4213-b278-d20669369a5b
---

# Robotics Engineer

**A robotics engineer builds machines that sense the world, decide what to do, and move to do it: factory arms, warehouse robots, delivery robots, drones, surgical robots, and now humanoid robots.**

## Before you start
<!-- bite: e5b63aad-f11b-4cc5-9f95-cd048a6bcc63 -->

You've read [[tech-careers/17-embedded-and-mechatronics-engineer|Embedded and Mechatronics Engineer]].

After this lesson you will be able to:

- describe what a robotics engineer does, and their normal day;
- name the skills a robot brings together;
- say what the numbers show about robots at work and where they are;
- list the route through the vault's robotics subject;
- describe the project that proves you can do the job.

## What a robotics engineer is
<!-- bite: d27ced87-f98e-47d9-859d-214adad47875 -->

Software that only moves pixels is one thing. A machine that moves itself, safely, in the real world is much harder. Who builds those? A robot is mechatronics ([[tech-careers/17-embedded-and-mechatronics-engineer|lesson 17]]) plus the ability to act on its own in a world that keeps changing.

## The skills a robot brings together
<!-- bite: 5d3717fa-1c3e-4f14-b221-2d57f1044017 -->

A robot needs more skills than almost any other machine:

1. **Mechanical design**: the arms, joints and wheels.
2. **Kinematics and control**: working out how to move each joint to put the hand where it should be, smoothly.
3. **Perception**: computer vision and other sensors, to see what's around it.
4. **Planning**: choosing a path that doesn't hit anything.
5. **Learning**: more and more, robots learn skills from data (reinforcement learning) and take instructions in plain language ([[tech-careers/09-ai-engineer|lesson 09]]'s language models).

No one engineer is expert in all five. Teams split them, and each engineer goes deep on one or two.

## Think of it like this
<!-- bite: 8221285d-77ba-42fe-856c-f8435b577813 -->

Think of teaching a child to pick up a cup. You don't think about it, but the child must see the cup, judge how far it is, move the arm, open the hand, grip hard enough not to drop it but not so hard it breaks, and adjust if someone moves it. A robotics engineer has to build every one of those steps, explicitly, and make them work every time.

Where the picture stops working: a child learns from a few tries. A robot needs thousands of examples or carefully written rules, and it can break itself, or hurt someone, while learning.

## Terms used in this lesson
<!-- bite: 5a3ad8c8-7bc6-4c31-b12a-60c6cb2c0d48 -->

1. **Kinematics**: Kinematics is the maths of motion: working out where the robot's hand ends up from its joint angles, and the reverse.
2. **Perception**: Perception is the robot making sense of its sensors: what's around it, and where.
3. **SLAM**: SLAM (simultaneous localisation and mapping) is a robot building a map of a new place while working out where it is on that map.
4. **ROS**: ROS (Robot Operating System) is the most widely used set of tools and libraries for writing robot software.
5. **Simulation**: Simulation is testing robot software in a virtual world first, so mistakes don't break real hardware.

## 1. A normal day
<!-- bite: c77ecb16-fba7-41c8-8374-0d39eedf9303 -->

![One normal day for a robotics engineer: stand-up, tuning the arm's motion planner, testing on the real robot, debugging the camera's perception, a safety review](images/tc-robotics-day.svg)

1. **9:00, stand-up.**
2. **9:30, tune the motion planner** in simulation: the arm takes a long, awkward path to reach the shelf.
3. **13:00, test on the real robot**: the simulation was fine, but the real arm overshoots. Friction the simulation didn't model.
4. **14:30, fix perception**: the camera misreads a shiny box as two boxes in bright light.
5. **16:00, safety review**: what happens if a person walks into the arm's path?

## 1. A normal day: what it tells you
<!-- bite: 7b2e794c-1f76-4473-9263-efe4fd909b51 -->

**Works in simulation is the start; works on the real robot, every time, safely, is the job.** The gap between the two (friction, lighting, wear, people walking past) is where robotics engineers spend most of their time.

## 2. Where it's heading: more robots every year
<!-- bite: eda12176-92ef-4d5f-9850-a6b18b251d1e -->

![International Federation of Robotics, World Robotics 2025: of about 4.66 million industrial robots working in 2024, China had 43.5%, Japan 9.7%, the United States 8.4%, South Korea 8.4% and Germany 6.0%](images/tc-ifr-stock.svg)

The International Federation of Robotics counted **542,000** industrial robots **installed in 2024**, more than double the number ten years earlier, and about **4.66 million** at work worldwide. **China** alone has **43.5%** of them.

## 2. Where it's heading: employers expect change
<!-- bite: 3d78f418-7f04-4b8a-bb04-204b6b44b84d -->

![World Economic Forum Future of Jobs 2025: 86% of employers expect AI to transform their business by 2030, 58% expect robots and autonomous systems to, and 41% energy technologies](images/tc-wef-robots.svg)

The World Economic Forum's *Future of Jobs Report 2025* found **58%** of employers expect **robots and autonomous systems** to transform their business by 2030, second only to AI (86%).

**Read that carefully, though**: the same report expects robots to *remove* more jobs overall than they create, mostly manual factory jobs. The jobs that grow are the ones that build, program and maintain the robots. That's this lesson's job.

**Humanoid robots** are drawing huge investment right now. Whether they become common in the next few years is a bet, not a fact; factory and warehouse robots are the steady demand.

## 3. What you need to know
<!-- bite: eca63e3b-cfd3-4205-b8eb-1109f10eaa11 -->

![The route through the vault for robotics: programming and linear algebra, sensors, actuators and kinematics, dynamics, control and planning, localisation and SLAM, ROS and safety, then computer vision and learning](images/tc-robotics-route.svg)

Learn them in the order the picture shows; the next part lists each one with its lesson.

## 3. What you need to know, in order
<!-- bite: 75c4351f-bb92-4a4f-9f16-aea332ea7d56 -->

1. [[programming-fundamentals/index|Programming Fundamentals]] (Python, then C++) and [[mathematics/04-linear-algebra/index|linear algebra]].
2. [[robotics/01-what-robotics-actually-is|What robotics is]], [[robotics/02-sensors-and-perception|sensors]], [[robotics/03-actuators-and-motion|actuators]], [[robotics/05-rigid-body-transforms|transforms]], [[robotics/06-forward-kinematics-and-dh-parameters|forward]] and [[robotics/08-inverse-kinematics|inverse kinematics]].
3. [[robotics/09-dynamics|Dynamics]], [[robotics/11-robot-control|robot control]] (with [[control-theory/index|Control Theory]]) and [[robotics/13-motion-planning|motion planning]].
4. [[robotics/14-state-estimation-and-filtering|State estimation]] and [[robotics/15-localisation-and-slam|localisation and SLAM]].
5. [[robotics/16-ros-and-robot-software|ROS]] and [[robotics/17-safety-and-real-time|safety and real-time]].
6. Learning: [[machine-learning/09-computer-vision/index|computer vision]] and [[machine-learning/08-deep-learning/index|deep learning]]. Reinforcement learning for robots is **not in the vault yet**.

The vault's [[mechatronics/index|Mechatronics]] subject (manipulators, kinematics, grasping) covers the same ground from the mechanical side.

## 4. How people get in
<!-- bite: 2a0b6f7a-712b-4312-8165-96e1b7508972 -->

**Usually with an engineering degree**: mechanical, mechatronics, electrical or computer engineering, sometimes computer science. Research-heavy robotics (learning, humanoids) often wants a master's or PhD. Industrial robotics (programming and maintaining factory robots) is open with a degree and hands-on skill.

The usual routes:

1. **Mechatronics or embedded engineer** ([[tech-careers/17-embedded-and-mechatronics-engineer|lesson 17]]), then robots.
2. **Software engineer** who learns ROS and the maths, joining on the software side.
3. **Machine learning engineer** ([[tech-careers/08-machine-learning-engineer|lesson 08]]) moving into robot perception or learning.
4. **Industrial automation** in a factory, then robotics.

## 4. How people get in: the proof project
<!-- bite: f4b0d3be-8776-4977-bc03-568e7491dda9 -->

**The proof project:** one robot that does a task on its own, in the real world:

1. a small wheeled robot or arm (a kit is fine) running ROS;
2. it senses something (camera or distance sensor) and acts on it: follow a line, avoid obstacles, pick up a coloured block;
3. tested in simulation first, then on the real robot, with a note on what was different;
4. a video of it working, failures included;
5. a write-up of the hardest bug: perception, control or mechanics.

Robotics competitions (school, university and online) are a strong way to show this. The vault's [[robotics/projects|Robotics projects]] give you builds to start with.

## 5. The Nigerian angle
<!-- bite: ed49bb64-0c5e-4deb-9e8c-19111a1c58d4 -->

**Few pure robotics jobs locally yet.** Most Nigerian robotics work is in **industrial automation**: factories for drinks, food, cement and oil and gas use automated machines and some robot arms, and need engineers to program and maintain them.

**Growing interest**: robotics clubs, school competitions and university teams are growing, and some start-ups work on drones for agriculture, mapping and delivery.

**Abroad is the main route for research robotics**: a master's abroad, or remote work on the software side (perception, simulation, ROS), which needs no lab.

We haven't found a reliable source for Nigerian robotics salaries, so this lesson doesn't quote one.

## Common pitfalls
<!-- bite: f17bcac8-c4ff-4e3e-999e-76735d6333b5 -->

1. **Simulation only.** Real robots surprise you. Get hardware, even a cheap kit, early.
2. **Skipping the maths.** Kinematics, control and estimation all rest on linear algebra and calculus.
3. **Trying to master everything.** Pick one or two of the five areas to go deep in.
4. **Forgetting safety.** A robot that can move can hurt someone. Design for that from the start.

## Check your understanding
<!-- bite: 9f1e5041-cbad-44d9-919c-d4215f92d60f -->

1. <!-- q: mcq id="b5cd3d47" -->
   A robot arm's software works in simulation, but the real arm overshoots its target. What's the most likely cause?

   - [ ] the simulation was perfect
   - [x] something real that the simulation didn't model, like friction or wear
   - [ ] the robot is too new
   - [ ] the camera was off

   <details><summary>Answer</summary>

   Something real the simulation left out, like friction, wear or motor differences. Closing that gap is much of the job.

   </details>

2. <!-- q: exact id="3e86b642" answer="43.5" accept="43.5%,43,44" -->
   The International Federation of Robotics counted about 4.66 million industrial robots at work in 2024: China 43.5%, Japan 9.7%, United States 8.4%, South Korea 8.4%, Germany 6.0%. What percentage were in China?

   <details><summary>Answer</summary>

   43.5%, more than the next four countries combined (32.5%).

   </details>

## Check your understanding: more questions
<!-- bite: e1c49df2-3611-4e88-8488-4adf8179e71c -->

1. <!-- q: open id="8b9c993d" -->
   Name four of the five skills a robot brings together.

   <details><summary>Answer</summary>

   Any four: mechanical design; kinematics and control; perception (vision and sensors); planning; learning (reinforcement learning and language models).

   </details>

2. <!-- q: open id="6b427f8f" -->
   The WEF found 58% of employers expect robots to transform their business by 2030, but the same report expects robots to remove more jobs than they create. How do both fit, and which jobs grow?

   <details><summary>Answer</summary>

   Robots replace many manual factory jobs, so overall they remove jobs. But the jobs that build, program and maintain robots grow, which is the robotics engineer's job.

   </details>

3. <!-- q: open id="9f7667c6" -->
   Where is most robotics-related work in Nigeria today?

   <details><summary>Answer</summary>

   Industrial automation in factories (drinks, food, cement, oil and gas): programming and maintaining automated machines and robot arms.

   </details>

## Before moving on
<!-- bite: ff0bfb22-f946-4ff8-9057-c5923081762a -->

You can describe a robotics engineer's job and day, name the skills a robot combines, read the numbers on robots at work, list the route through the vault, and describe a proof project.

**Next:** [[tech-careers/19-systems-engineer|Systems Engineer]]: making all the parts of a big system work together.

## About this lesson
<!-- bite: b85b9f09-9195-4a52-a4e7-f97da6e3ad53 -->

- **Level:** beginner. Part of [[tech-careers/index|Tech Careers]].
- **Sources:** International Federation of Robotics, [*World Robotics 2025*](https://ifr.org/ifr-press-releases/news/global-robot-demand-in-factories-doubles-over-10-years) press release (542,000 industrial robots installed in 2024, more than double ten years earlier; about 4.66 million in operation; stock shares China 43.5%, Japan 9.7%, United States 8.4%, South Korea 8.4%, Germany 6.0%). World Economic Forum, [*Future of Jobs Report 2025*, drivers of labour-market transformation](https://www.weforum.org/publications/the-future-of-jobs-report-2025/in-full/1-drivers-of-labour-market-transformation/) (58% of employers expect robots and autonomous systems to transform their business by 2030; AI 86%; energy 41%; robots the largest net job displacer). Checked 2026-12-09.
- **Not checked:** Nigerian salary figures; none quoted. No official count of "robotics engineer" as a job title.
- **Pictures:** made by `scripts/diagrams/careers.py`; the normal day is an illustration, not survey data.
- **Written:** 2026-12-09. Reported, not lived.
