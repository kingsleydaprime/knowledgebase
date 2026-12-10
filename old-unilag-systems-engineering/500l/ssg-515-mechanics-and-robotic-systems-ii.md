---
id: 1d3830be-98ae-43de-9164-9d6a21cbce7f
kind: guide
---

# SSG 515: Mechanics and Robotic Systems II

**This page lists every topic in SSG 515's course outline, and each topic links to the lesson that teaches it.**

Below the list, each topic has its own section: the sub-topics it is made of, each linked straight to the part of the lesson that teaches it, and the past exam questions on it with worked answers.

- **Level:** 500 Level, first semester
- **Units:** 3
- **Status:** Elective (Artificial Intelligence and Mechatronics)
- **Prerequisite:** SSG 437

## Topics

1. [[mechatronics/31-numerical-inverse-kinematics|Numerical methods for inverse kinematics of manipulators]]
2. [[mechatronics/32-redundancy-and-singularities|Handling redundancy]]
3. [[mechatronics/32-redundancy-and-singularities|Handling singularities]]
4. [[mechatronics/33-manipulator-performance-evaluation|Manipulator performance evaluation]]
5. [[mechatronics/33-manipulator-performance-evaluation|Manipulator optimisation]]
6. [[mechatronics/34-parallel-manipulators|Kinematics of parallel manipulators]]
7. [[mechatronics/35-robot-dynamics|Dynamics of parallel manipulators]]
8. [[mechatronics/36-multi-fingered-grasping|Multi-fingered hand grasping]]
9. [[mechatronics/36-multi-fingered-grasping|Multi-fingered manipulation]]
10. [[mechatronics/37-compliant-motion-and-obstacle-avoidance|Obstacle avoidance]]
11. [[mechatronics/37-compliant-motion-and-obstacle-avoidance|Robot constrained motion]]
12. [[mechatronics/37-compliant-motion-and-obstacle-avoidance|Robot compliant motion]]

## Numerical methods for inverse kinematics of manipulators

What this topic is made of, in the order the lessons teach it. *(Asked in past papers)* marks the parts the question bank has questions on.

- **[[mechatronics/31-numerical-inverse-kinematics#The Jacobian|The Jacobian]]** *(asked in past papers)*: The Jacobian links small joint movements to small movements of the hand.
- **[[mechatronics/31-numerical-inverse-kinematics#When the Jacobian is singular|When the Jacobian is singular]]** *(asked in past papers)*: At some poses the Jacobian can't be inverted and the arm loses a direction of movement.
- **[[mechatronics/31-numerical-inverse-kinematics#Method 1: Newton–Raphson|Newton–Raphson]]** *(asked in past papers)*: Newton–Raphson corrects the joint angles with the inverse Jacobian until the hand reaches the target.
- **[[mechatronics/31-numerical-inverse-kinematics#The four methods side by side|Jacobian transpose, pseudoinverse and damped least squares]]** *(asked in past papers)*: Three other ways to make each correction, safer near singular poses.
- **[[mechatronics/31-numerical-inverse-kinematics#Exam Q5: check reachability first|Check reachability first]]** *(asked in past papers)*: Before iterating, check the target is within the arm's reach.

Past questions, with worked answers:

- [[mechatronics/31-numerical-inverse-kinematics#Exam Q5: iteration 1|Exam Q5, iteration 1 (worked in the lesson)]]

Quick checks at the end of each lesson: [[mechatronics/31-numerical-inverse-kinematics#Check your understanding|Numerical Methods for Inverse Kinematics]].

## Handling redundancy

What this topic is made of, in the order the lessons teach it. *(Asked in past papers)* marks the parts the question bank has questions on.

- **[[mechatronics/32-redundancy-and-singularities#Redundancy and its degree|Redundancy and its degree]]**: A redundant arm has more joints than the task needs, so it can reach a point in many ways.
- **[[mechatronics/32-redundancy-and-singularities#The six benefits of redundancy|The benefits of redundancy]]**: Spare joints let the arm avoid obstacles, limits and singular poses.
- **[[mechatronics/32-redundancy-and-singularities#Strategy 2: null-space projection|Null-space projection]]**: Extra joint motion that doesn't move the hand is used for a second goal.

Past questions, with worked answers:

- [[mechatronics/32-redundancy-and-singularities#The tutorial questions|The tutorial questions (worked in the lesson)]]

Quick checks at the end of each lesson: [[mechatronics/32-redundancy-and-singularities#Check your understanding|Redundancy and Singularities]].

## Handling singularities

What this topic is made of, in the order the lessons teach it. *(Asked in past papers)* marks the parts the question bank has questions on.

- **[[mechatronics/32-redundancy-and-singularities#The singularity condition|The singularity condition]]**: A pose is singular when the Jacobian's determinant is zero.
- **[[mechatronics/32-redundancy-and-singularities#The four types of singularity|The four types of singularity]]**: Wrist, arm, base and elbow singularities each remove a direction the hand can move in.
- **[[mechatronics/32-redundancy-and-singularities#Measuring how close you are: manipulability|Manipulability]]**: Manipulability is a number that shrinks to zero as the arm nears a singular pose.
- **[[mechatronics/32-redundancy-and-singularities#Strategy 3: singularity avoidance|Singularity avoidance]]**: Plan the motion to keep manipulability above a safe level.

Past questions, with worked answers:

- [[mechatronics/32-redundancy-and-singularities#The tutorial questions|The tutorial questions (worked in the lesson)]]

Quick checks at the end of each lesson: [[mechatronics/32-redundancy-and-singularities#Check your understanding|Redundancy and Singularities]].

## Manipulator performance evaluation

What this topic is made of, in the order the lessons teach it. *(Asked in past papers)* marks the parts the question bank has questions on.

- **[[mechatronics/33-manipulator-performance-evaluation#Workspace bounds|Workspace bounds]]**: The workspace is every point the hand can reach.
- **[[mechatronics/33-manipulator-performance-evaluation#Joint performance index|Joint performance index]]**: A number that says how far the joints are from their limits.
- **[[mechatronics/33-manipulator-performance-evaluation#Manipulability at a pose|Manipulability at a pose]]**: How freely the hand can move in every direction at one pose.

Quick checks at the end of each lesson: [[mechatronics/33-manipulator-performance-evaluation#Check your understanding|Manipulator Performance Evaluation]].

## Manipulator optimisation

What this topic is made of, in the order the lessons teach it. *(Asked in past papers)* marks the parts the question bank has questions on.

- **[[mechatronics/33-manipulator-performance-evaluation#Using the indices to improve a design|Using the indices to improve a design]]**: Link lengths and joint limits are changed to raise the performance indices.
- **[[mechatronics/33-manipulator-performance-evaluation#A task-based index and error propagation|A task-based index]]**: Scoring a design on the poses a real task needs, and how joint errors spread to the hand.

Quick checks at the end of each lesson: [[mechatronics/33-manipulator-performance-evaluation#Check your understanding|Manipulator Performance Evaluation]].

## Kinematics of parallel manipulators

What this topic is made of, in the order the lessons teach it. *(Asked in past papers)* marks the parts the question bank has questions on.

- **[[mechatronics/34-parallel-manipulators#What changes from serial to parallel|Serial against parallel]]**: A parallel robot holds its platform with several legs at once, so it is stiffer but has a smaller workspace.
- **[[mechatronics/34-parallel-manipulators#Inverse kinematics, leg by leg|Forward and inverse kinematics, leg by leg]]** *(asked in past papers)*: For a parallel robot, inverse kinematics is the easy direction: each leg is worked out on its own.
- **[[mechatronics/34-parallel-manipulators#The Jacobian of the legs|The Jacobian of the legs]]** *(asked in past papers)*: Each column says how fast a leg tip moves when only that leg's joint turns.
- **[[mechatronics/34-parallel-manipulators#Joint velocities: the minimum-norm solution|Joint velocities]]** *(asked in past papers)*: The joint speeds for a wanted platform velocity, using the smallest-size solution.

Past questions, with worked answers:

- [[mechatronics/34-parallel-manipulators#Exam Q4: the Jacobian and its health|Exam Q4: the Jacobian and its health (worked in the lesson)]]
- [[mechatronics/34-parallel-manipulators#Exam Q4: the joint velocities|Exam Q4: the joint velocities (worked in the lesson)]]

Quick checks at the end of each lesson: [[mechatronics/34-parallel-manipulators#Check your understanding|Parallel Manipulators]].

## Dynamics of parallel manipulators

What this topic is made of, in the order the lessons teach it. *(Asked in past papers)* marks the parts the question bank has questions on.

- **[[mechatronics/35-robot-dynamics#The Newton–Euler method|The Newton–Euler method]]**: Newton–Euler writes force and torque balances link by link.
- **[[mechatronics/35-robot-dynamics#The Lagrangian method|The Lagrangian method]]**: Lagrange gets the equations of motion from the kinetic and potential energy.
- **[[mechatronics/35-robot-dynamics#The state-space form|The state-space form]]**: The equations are rewritten as first-order ones so they can be simulated and controlled.
- **[[mechatronics/35-robot-dynamics#Torques to hold a load: τ = JᵀF|Torques to hold a load]]**: The joint torques needed to hold a force at the hand are the Jacobian transpose times that force.

Quick checks at the end of each lesson: [[mechatronics/35-robot-dynamics#Check your understanding|Robot Dynamics: Newton–Euler and Lagrangian]].

## Multi-fingered hand grasping

What this topic is made of, in the order the lessons teach it. *(Asked in past papers)* marks the parts the question bank has questions on.

- **[[mechatronics/36-multi-fingered-grasping#Friction: why squeezing holds things up|Friction]]**: Squeezing creates friction, which is what stops a held object from sliding out.
- **[[mechatronics/36-multi-fingered-grasping#Equilibrium of the grasped object|Equilibrium of the grasped object]]**: The finger forces and the object's weight must balance.
- **[[mechatronics/36-multi-fingered-grasping#Force closure and form closure|Force closure and form closure]]**: Form closure traps the object by shape; force closure holds it by friction and squeezing.

Past questions, with worked answers:

- [[mechatronics/36-multi-fingered-grasping#Tutorial Q1: three fingers, torque test|Tutorial Q1: three fingers, torque test (worked in the lesson)]]

Quick checks at the end of each lesson: [[mechatronics/36-multi-fingered-grasping#Check your understanding|Multi-Fingered Grasping]].

## Multi-fingered manipulation

What this topic is made of, in the order the lessons teach it. *(Asked in past papers)* marks the parts the question bank has questions on.

- **[[mechatronics/36-multi-fingered-grasping#Tutorials Q4 and Q5: grasp quality|Grasp quality]]**: Simple measures of how secure a grasp is.
- **[[mechatronics/36-multi-fingered-grasping#Dexterity: finger placement and force distribution|Dexterity]]**: Where the fingers go and how the force is shared decide how well the hand can move the object.

Quick checks at the end of each lesson: [[mechatronics/36-multi-fingered-grasping#Check your understanding|Multi-Fingered Grasping]].

## Obstacle avoidance

What this topic is made of, in the order the lessons teach it. *(Asked in past papers)* marks the parts the question bank has questions on.

- **[[mechatronics/37-compliant-motion-and-obstacle-avoidance#Step 2: potential fields|Potential fields]]**: The goal pulls the robot and obstacles push it away, like charges.
- **[[mechatronics/37-compliant-motion-and-obstacle-avoidance#The local-minimum trap|The local-minimum trap]]**: The pulls and pushes can cancel out and leave the robot stuck short of the goal.

Past questions, with worked answers:

- [[mechatronics/37-compliant-motion-and-obstacle-avoidance#T_6 Q3: a robot inside the obstacle zone|Tutorial 6 Q3: a robot inside the obstacle zone (worked in the lesson)]]

Quick checks at the end of each lesson: [[mechatronics/37-compliant-motion-and-obstacle-avoidance#Check your understanding|Compliant Motion and Obstacle Avoidance]].

## Robot constrained motion

What this topic is made of, in the order the lessons teach it. *(Asked in past papers)* marks the parts the question bank has questions on.

- **[[mechatronics/37-compliant-motion-and-obstacle-avoidance#Constrained motion: check the reach first|Check the reach first]]**: Before planning, check the target is reachable within the joint limits.
- **[[mechatronics/37-compliant-motion-and-obstacle-avoidance#Constrained optimisation for joint and workspace limits|Constrained optimisation]]**: The motion is chosen as the best one that keeps every joint and position within its limits.

Quick checks at the end of each lesson: [[mechatronics/37-compliant-motion-and-obstacle-avoidance#Check your understanding|Compliant Motion and Obstacle Avoidance]].

## Robot compliant motion

What this topic is made of, in the order the lessons teach it. *(Asked in past papers)* marks the parts the question bank has questions on.

- **[[mechatronics/37-compliant-motion-and-obstacle-avoidance#Compliance: a robot that gives|Compliance]]**: A compliant robot gives a little when it touches something, instead of pushing at full force.

Quick checks at the end of each lesson: [[mechatronics/37-compliant-motion-and-obstacle-avoidance#Check your understanding|Compliant Motion and Obstacle Avoidance]].

## About this page

The details come from the old UNILAG B.Sc. Systems Engineering curriculum. Where one line of the outline named several topics, each one is listed on its own. The topics are listed in the order you learn them, which is not always the order of the official outline. A topic marked *not written yet* has no lesson in the vault yet. The sub-topics under each topic come from its lessons; a topic whose lesson is still *Coming soon* gets its sub-topics once the lesson is written. *(Asked in past papers)* is only shown where a question bank has a question on it.

Back to [[old-unilag-systems-engineering/index|all courses]].
