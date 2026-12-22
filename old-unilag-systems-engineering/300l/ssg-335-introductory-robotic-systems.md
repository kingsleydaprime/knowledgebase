---
id: d3edcc9b-b23d-4985-b145-92fdc6aed138
kind: guide
---

# SSG 335: Introductory Robotic Systems

**This page is the contents of SSG 335: every topic in the course outline, the lessons that teach it, and every part of each lesson you read.**

- **Level:** 300 Level, first semester
- **Units:** 2
- **Status:** Compulsory

## Topics

Read the topics in order. Under each topic is every part you read, in the order the lessons teach it, and each one links straight to it. Where a line says *worked examples*, start at the first one and work through them all.

1. **[[robotics/01-what-robotics-actually-is|What a robot is]]**
   - [[robotics/01-what-robotics-actually-is#What robotics is|What robotics is]]
   - [[robotics/01-what-robotics-actually-is#The loop|The loop]]
   - [[robotics/01-what-robotics-actually-is#Why this is harder than software|Why this is harder than software]]
   - [[robotics/01-what-robotics-actually-is#The three layers|The three layers]]
   - [[robotics/01-what-robotics-actually-is#The three questions|The three questions]]
   - [[robotics/01-what-robotics-actually-is#Kinds of robot|Kinds of robot]]
   - [[robotics/01-what-robotics-actually-is#Degrees of freedom|Degrees of freedom]]
   - [[robotics/01-what-robotics-actually-is#What you actually build|What you actually build]]
   - [[robotics/01-what-robotics-actually-is#Reading this track|Reading this track]]
2. **[[robotics/01-what-robotics-actually-is|Types and classification of robots]]**
   - Taught together with What a robot is: [[robotics/01-what-robotics-actually-is|read the same lesson]]
3. **[[robotics/01-what-robotics-actually-is|Uses of robots]]**
   - Taught together with What a robot is: [[robotics/01-what-robotics-actually-is|read the same lesson]]
4. **[[robotics/02-sensors-and-perception|Robot sensors]]**
   - [[robotics/02-sensors-and-perception#What a sensor is|What a sensor is]]
   - [[robotics/02-sensors-and-perception#The two questions|The two questions]]
   - [[robotics/02-sensors-and-perception#Encoders|Encoders]]
   - [[robotics/02-sensors-and-perception#IMUs|IMUs]]
   - [[robotics/02-sensors-and-perception#Range and depth|Range and depth]]
   - [[robotics/02-sensors-and-perception#Cameras|Cameras]]
   - [[robotics/02-sensors-and-perception#Force and torque|Force and torque]]
   - [[robotics/02-sensors-and-perception#GPS and absolute positioning|GPS and absolute positioning]]
   - [[robotics/02-sensors-and-perception#The rules|The rules]]
5. **[[robotics/03-actuators-and-motion|Robot drive systems]]**
   - [[robotics/03-actuators-and-motion#What an actuator is|What an actuator is]]
   - [[robotics/03-actuators-and-motion#The choice|The choice]]
   - [[robotics/03-actuators-and-motion#Brushed DC|Brushed DC]]
   - [[robotics/03-actuators-and-motion#Brushless|Brushless]]
   - [[robotics/03-actuators-and-motion#Steppers|Steppers]]
   - [[robotics/03-actuators-and-motion#Servos|Servos]]
   - [[robotics/03-actuators-and-motion#Gearing|Gearing]]
   - [[robotics/03-actuators-and-motion#Drivers|Drivers]]
   - [[robotics/03-actuators-and-motion#Power|Power]]
   - [[robotics/03-actuators-and-motion#From command to motion|From command to motion]]
6. **[[robotics/04-robot-manufacturers-and-kits|Robot manufacturers]]**
7. **[[robotics/04-robot-manufacturers-and-kits|Robot assembly kits]]**
8. **[[robotics/05-rigid-body-transforms|Coordinates and transformations]]**
   - [[robotics/05-rigid-body-transforms#What a rigid body transform is|What a rigid body transform is]]
   - [[robotics/05-rigid-body-transforms#Why this comes first|Why this comes first]]
   - [[robotics/05-rigid-body-transforms#Frames|Frames]]
   - [[robotics/05-rigid-body-transforms#Rotations|Rotations]]
   - [[robotics/05-rigid-body-transforms#Homogeneous transforms|Homogeneous transforms]]
   - [[robotics/05-rigid-body-transforms#Transform trees|Transform trees]]
   - [[robotics/05-rigid-body-transforms#Conventions to pin down|Conventions to pin down]]
   - [[robotics/05-rigid-body-transforms#Debugging transforms|Debugging transforms]]
9. **[[robotics/06-forward-kinematics-and-dh-parameters|The workspace]]**
   - [[robotics/06-forward-kinematics-and-dh-parameters#What forward kinematics is|What forward kinematics is]]
   - [[robotics/06-forward-kinematics-and-dh-parameters#The problem|The problem]]
   - [[robotics/06-forward-kinematics-and-dh-parameters#A worked two-link arm|A worked two-link arm]]
   - [[robotics/06-forward-kinematics-and-dh-parameters#Denavit–Hartenberg parameters|Denavit–Hartenberg parameters]]
   - [[robotics/06-forward-kinematics-and-dh-parameters#Common arm geometries|Common arm geometries]]
   - [[robotics/06-forward-kinematics-and-dh-parameters#The spherical wrist|The spherical wrist]]
   - [[robotics/06-forward-kinematics-and-dh-parameters#The tool frame|The tool frame]]
   - [[robotics/06-forward-kinematics-and-dh-parameters#Where forward kinematics is used|Where forward kinematics is used]]
   - [[robotics/06-forward-kinematics-and-dh-parameters#Practical notes|Practical notes]]
10. **[[robotics/16-ros-and-robot-software|The robot–computer interface]]**
   - [[robotics/16-ros-and-robot-software#What ROS is|What ROS is]]
   - [[robotics/16-ros-and-robot-software#Why an architecture at all|Why an architecture at all]]
   - [[robotics/16-ros-and-robot-software#Core concepts|Core concepts]]
   - [[robotics/16-ros-and-robot-software#The transform system|The transform system]]
   - [[robotics/16-ros-and-robot-software#ROS 1 vs ROS 2|ROS 1 vs ROS 2]]
   - [[robotics/16-ros-and-robot-software#Structuring a robot system|Structuring a robot system]]
   - [[robotics/16-ros-and-robot-software#The ecosystem|The ecosystem]]
   - [[robotics/16-ros-and-robot-software#Description formats|Description formats]]
   - [[robotics/16-ros-and-robot-software#Debugging|Debugging]]
   - [[robotics/16-ros-and-robot-software#Beyond ROS|Beyond ROS]]
11. **[[robotics/16-ros-and-robot-software|Robot programming]]**
   - Taught together with The robot–computer interface above: the same parts

## About this page

The details come from the old UNILAG B.Sc. Systems Engineering curriculum. Where one line of the outline named several topics, each one is listed on its own. The topics are listed in the order you learn them, which is not always the order of the official outline. A topic whose lesson isn't written yet opens its Coming soon page. A topic marked *coming soon* gets its parts listed once its lesson is written.

Back to [[old-unilag-systems-engineering/index|all courses]].
