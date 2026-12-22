---
id: bc28ce38-f344-418a-bd8d-6a45a8041c7f
kind: guide
---

# LAG-SSG 353: Introductory Robotic Systems

**This page is the contents of LAG-SSG 353: every topic in the course content, the lessons that teach it, and every part of each lesson you read.**

- **Level:** 300 Level, first semester
- **Units:** 2
- **Status:** Compulsory

## Topics

Read the topics in order. Under each topic is every part you read, in the order the lessons teach it, and each one links straight to it. Where a line says *worked examples*, start at the first one and work through them all.

1. **[[robotics/01-what-robotics-actually-is|What robotics is; industrial, mobile, service, serial and parallel robots]]**
   - [[robotics/01-what-robotics-actually-is#What robotics is|What robotics is]]
   - [[robotics/01-what-robotics-actually-is#The loop|The loop]]
   - [[robotics/01-what-robotics-actually-is#Why this is harder than software|Why this is harder than software]]
   - [[robotics/01-what-robotics-actually-is#The three layers|The three layers]]
   - [[robotics/01-what-robotics-actually-is#The three questions|The three questions]]
   - [[robotics/01-what-robotics-actually-is#Kinds of robot|Kinds of robot]]
   - [[robotics/01-what-robotics-actually-is#Degrees of freedom|Degrees of freedom]]
   - [[robotics/01-what-robotics-actually-is#What you actually build|What you actually build]]
   - [[robotics/01-what-robotics-actually-is#Reading this track|Reading this track]]
2. **[[robotics/02-sensors-and-perception|Robot sensors]]**
   - [[robotics/02-sensors-and-perception#What a sensor is|What a sensor is]]
   - [[robotics/02-sensors-and-perception#The two questions|The two questions]]
   - [[robotics/02-sensors-and-perception#Encoders|Encoders]]
   - [[robotics/02-sensors-and-perception#IMUs|IMUs]]
   - [[robotics/02-sensors-and-perception#Range and depth|Range and depth]]
   - [[robotics/02-sensors-and-perception#Cameras|Cameras]]
   - [[robotics/02-sensors-and-perception#Force and torque|Force and torque]]
   - [[robotics/02-sensors-and-perception#GPS and absolute positioning|GPS and absolute positioning]]
   - [[robotics/02-sensors-and-perception#The rules|The rules]]
3. **[[robotics/03-actuators-and-motion|Robot actuators]]**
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
4. **[[robotics/05-rigid-body-transforms|Rigid motion, homogeneous transformations, unit quaternions and the product of exponentials]]**
   - [[robotics/05-rigid-body-transforms#What a rigid body transform is|What a rigid body transform is]]
   - [[robotics/05-rigid-body-transforms#Why this comes first|Why this comes first]]
   - [[robotics/05-rigid-body-transforms#Frames|Frames]]
   - [[robotics/05-rigid-body-transforms#Rotations|Rotations]]
   - [[robotics/05-rigid-body-transforms#Homogeneous transforms|Homogeneous transforms]]
   - [[robotics/05-rigid-body-transforms#Transform trees|Transform trees]]
   - [[robotics/05-rigid-body-transforms#Conventions to pin down|Conventions to pin down]]
   - [[robotics/05-rigid-body-transforms#Debugging transforms|Debugging transforms]]
5. **[[robotics/06-forward-kinematics-and-dh-parameters|Joints, degrees of freedom, D-H parameters and forward kinematics]]**
   - [[robotics/06-forward-kinematics-and-dh-parameters#What forward kinematics is|What forward kinematics is]]
   - [[robotics/06-forward-kinematics-and-dh-parameters#The problem|The problem]]
   - [[robotics/06-forward-kinematics-and-dh-parameters#A worked two-link arm|A worked two-link arm]]
   - [[robotics/06-forward-kinematics-and-dh-parameters#Denavit–Hartenberg parameters|Denavit–Hartenberg parameters]]
   - [[robotics/06-forward-kinematics-and-dh-parameters#Common arm geometries|Common arm geometries]]
   - [[robotics/06-forward-kinematics-and-dh-parameters#The spherical wrist|The spherical wrist]]
   - [[robotics/06-forward-kinematics-and-dh-parameters#The tool frame|The tool frame]]
   - [[robotics/06-forward-kinematics-and-dh-parameters#Where forward kinematics is used|Where forward kinematics is used]]
   - [[robotics/06-forward-kinematics-and-dh-parameters#Practical notes|Practical notes]]
6. **[[robotics/08-inverse-kinematics|Inverse kinematics, arm configuration, task and joint space]]**
   - [[robotics/08-inverse-kinematics#What inverse kinematics is|What inverse kinematics is]]
   - [[robotics/08-inverse-kinematics#Why it's hard|Why it's hard]]
   - [[robotics/08-inverse-kinematics#Analytical IK|Analytical IK]]
   - [[robotics/08-inverse-kinematics#Numerical IK|Numerical IK]]
   - [[robotics/08-inverse-kinematics#Choosing among solutions|Choosing among solutions]]
   - [[robotics/08-inverse-kinematics#Redundancy|Redundancy]]
   - [[robotics/08-inverse-kinematics#Practical notes|Practical notes]]
7. **[[robotics/07-jacobians-and-singularities|The manipulator Jacobian, singularities and manipulability]]**
   - [[robotics/07-jacobians-and-singularities#What the Jacobian is|What the Jacobian is]]
   - [[robotics/07-jacobians-and-singularities#The Jacobian|The Jacobian]]
   - [[robotics/07-jacobians-and-singularities#Computing it|Computing it]]
   - [[robotics/07-jacobians-and-singularities#What it's used for|What it's used for]]
   - [[robotics/07-jacobians-and-singularities#Singularities|Singularities]]
   - [[robotics/07-jacobians-and-singularities#Measuring closeness|Measuring closeness]]
   - [[robotics/07-jacobians-and-singularities#Dealing with them|Dealing with them]]
   - [[robotics/07-jacobians-and-singularities#Practical notes|Practical notes]]
8. **[[robotics/13-motion-planning|Path and trajectory planning]]**
   - [[robotics/13-motion-planning#What motion planning is|What motion planning is]]
   - [[robotics/13-motion-planning#Configuration space|Configuration space]]
   - [[robotics/13-motion-planning#Collision checking|Collision checking]]
   - [[robotics/13-motion-planning#Grid and graph search|Grid and graph search]]
   - [[robotics/13-motion-planning#Sampling-based planning|Sampling-based planning]]
   - [[robotics/13-motion-planning#Optimisation-based planning|Optimisation-based planning]]
   - [[robotics/13-motion-planning#Nonholonomic constraints|Nonholonomic constraints]]
   - [[robotics/13-motion-planning#From path to trajectory|From path to trajectory]]
   - [[robotics/13-motion-planning#Task and behaviour layers|Task and behaviour layers]]
   - [[robotics/13-motion-planning#Practical notes|Practical notes]]
9. **[[robotics/16-ros-and-robot-software|Robotics middleware: ROS, YARP, OROCOS and Microsoft RDS]]**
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
10. **[[robotics/04-robot-manufacturers-and-kits|Open-source projects with basic sensors and actuators]]**

## About this page

The details come from the University of Lagos Department of Systems Engineering student handbook for the B.Eng. Systems Engineering programme (2024–2026), which follows the CCMAS curriculum. Where one line of the course content named several topics, they are split or grouped so each line stands alone, and the topics are listed in the order you learn them. A topic whose lesson isn't written yet opens its Coming soon page.

Back to [[unilag-ccmas-systems-engineering/index|all courses]].
