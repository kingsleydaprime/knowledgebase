---
id: db450882-0fd9-4eaf-8e3a-0cc7329638b4
kind: guide
---

# SSG 527: Control of Robots and Human Arms

**This page lists every topic in SSG 527's course outline, and each topic links to the lesson that teaches it.**

Below the list, each topic has its own section: the sub-topics it is made of, each linked straight to the part of the lesson that teaches it, and the past exam questions on it with worked answers.

- **Level:** 500 Level, second semester
- **Units:** 2
- **Status:** Elective (Artificial Intelligence and Mechatronics, with SSG 528 as the alternative)

## Topics

1. [[mechatronics/29-serial-and-parallel-manipulators|Robot arm design]]
2. [[robotics/03-actuators-and-motion|Robot actuation]]
3. [[robotics/09-dynamics|Identifying actuator dynamics]]
4. [[robotics/09-dynamics|Identifying joint dynamics]]
5. [[robotics/09-dynamics|Inertial parameter estimation]]
6. [[robotics/09-dynamics|Model-based position control]]
7. [[robotics/09-dynamics|Model-based force control]]
8. [[robotics/10-kinematic-calibration|Kinematic calibration]]
9. [[robotics/11-robot-control|Teleoperation]]
10. [[robotics/12-human-operator-dynamics|Human operator dynamics]]

## Robot arm design

What this topic is made of, in the order the lessons teach it. *(Asked in past papers)* marks the parts the question bank has questions on.

- **[[mechatronics/29-serial-and-parallel-manipulators#Serial manipulators: strengths|Serial manipulators]]**: Joints in a chain give a large workspace, but errors add up along the chain.
- **[[mechatronics/29-serial-and-parallel-manipulators#Parallel manipulators: strengths|Parallel manipulators]]**: Several legs hold the platform, making it stiff and precise but with a small workspace.
- **[[mechatronics/29-serial-and-parallel-manipulators#Choosing between them|Choosing between them]]**: The task's reach, load and accuracy decide which build fits.

Quick checks at the end of each lesson: [[mechatronics/29-serial-and-parallel-manipulators#Check your understanding|Serial and Parallel Manipulators]].

## Robot actuation

What this topic is made of, in the order the lessons teach it. *(Asked in past papers)* marks the parts the question bank has questions on.

- **[[robotics/03-actuators-and-motion#Brushless|Brushed and brushless DC motors]]**: Brushed motors are simple and cheap; brushless ones last longer and give more power for their size.
- **[[robotics/03-actuators-and-motion#Servos|Steppers and servos]]**: Steppers move in fixed steps without feedback; servos use feedback to hold a commanded position.
- **[[robotics/03-actuators-and-motion#Gearing|Gearing]]**: Gears trade speed for torque.
- **[[robotics/03-actuators-and-motion#From command to motion|From command to motion]]**: A command goes through the driver and power supply to the motor and out to the joint.

## Identifying actuator dynamics

What this topic is made of, in the order the lessons teach it. *(Asked in past papers)* marks the parts the question bank has questions on.

- **[[robotics/09-dynamics#The equation of motion|The equation of motion]]**: Joint torques equal the mass matrix times acceleration plus Coriolis, gravity and friction terms.
- **[[robotics/09-dynamics#Identification|Identification]]**: Masses, inertias and friction are estimated from measured motion and torques.
- **[[robotics/09-dynamics#Model-based control|Model-based control]]**: The controller uses the dynamic model to work out the torques a motion needs.
- **[[robotics/09-dynamics#Force and impedance control|Force and impedance control]]**: Controlling the force the robot presses with, or how stiff it feels, instead of only its position.

## Identifying joint dynamics

What this topic is made of, in the order the lessons teach it. *(Asked in past papers)* marks the parts the question bank has questions on.

- **[[robotics/09-dynamics#The equation of motion|The equation of motion]]**: Joint torques equal the mass matrix times acceleration plus Coriolis, gravity and friction terms.
- **[[robotics/09-dynamics#Identification|Identification]]**: Masses, inertias and friction are estimated from measured motion and torques.
- **[[robotics/09-dynamics#Model-based control|Model-based control]]**: The controller uses the dynamic model to work out the torques a motion needs.
- **[[robotics/09-dynamics#Force and impedance control|Force and impedance control]]**: Controlling the force the robot presses with, or how stiff it feels, instead of only its position.

## Inertial parameter estimation

What this topic is made of, in the order the lessons teach it. *(Asked in past papers)* marks the parts the question bank has questions on.

- **[[robotics/09-dynamics#The equation of motion|The equation of motion]]**: Joint torques equal the mass matrix times acceleration plus Coriolis, gravity and friction terms.
- **[[robotics/09-dynamics#Identification|Identification]]**: Masses, inertias and friction are estimated from measured motion and torques.
- **[[robotics/09-dynamics#Model-based control|Model-based control]]**: The controller uses the dynamic model to work out the torques a motion needs.
- **[[robotics/09-dynamics#Force and impedance control|Force and impedance control]]**: Controlling the force the robot presses with, or how stiff it feels, instead of only its position.

## Model-based position control

What this topic is made of, in the order the lessons teach it. *(Asked in past papers)* marks the parts the question bank has questions on.

- **[[robotics/09-dynamics#The equation of motion|The equation of motion]]**: Joint torques equal the mass matrix times acceleration plus Coriolis, gravity and friction terms.
- **[[robotics/09-dynamics#Identification|Identification]]**: Masses, inertias and friction are estimated from measured motion and torques.
- **[[robotics/09-dynamics#Model-based control|Model-based control]]**: The controller uses the dynamic model to work out the torques a motion needs.
- **[[robotics/09-dynamics#Force and impedance control|Force and impedance control]]**: Controlling the force the robot presses with, or how stiff it feels, instead of only its position.

## Model-based force control

What this topic is made of, in the order the lessons teach it. *(Asked in past papers)* marks the parts the question bank has questions on.

- **[[robotics/09-dynamics#The equation of motion|The equation of motion]]**: Joint torques equal the mass matrix times acceleration plus Coriolis, gravity and friction terms.
- **[[robotics/09-dynamics#Identification|Identification]]**: Masses, inertias and friction are estimated from measured motion and torques.
- **[[robotics/09-dynamics#Model-based control|Model-based control]]**: The controller uses the dynamic model to work out the torques a motion needs.
- **[[robotics/09-dynamics#Force and impedance control|Force and impedance control]]**: Controlling the force the robot presses with, or how stiff it feels, instead of only its position.

## Teleoperation

What this topic is made of, in the order the lessons teach it. *(Asked in past papers)* marks the parts the question bank has questions on.

- **[[robotics/11-robot-control#The cascade|The control cascade]]**: Position, velocity and current loops nest inside each other.
- **[[robotics/11-robot-control#Joint space vs Cartesian space|Joint space and Cartesian space]]**: Control the joint angles directly, or the hand's position and orientation.
- **[[robotics/11-robot-control#Compliance and interaction|Compliance and interaction]]**: A robot touching things must give a little, or it pushes too hard.

## About this page

The details come from the old UNILAG B.Sc. Systems Engineering curriculum. Where one line of the outline named several topics, each one is listed on its own. The topics are listed in the order you learn them, which is not always the order of the official outline. A topic marked *not written yet* has no lesson in the vault yet. The sub-topics under each topic come from its lessons; a topic whose lesson is still *Coming soon* gets its sub-topics once the lesson is written. *(Asked in past papers)* is only shown where a question bank has a question on it.

Back to [[old-unilag-systems-engineering/index|all courses]].
