---
id: 3a626172-6b02-4fde-b388-503772f2af9b
kind: guide
---

# LAG-SSG 561: Advanced Robotic Systems

**This page is the contents of LAG-SSG 561: every topic in the course content, the lessons that teach it, and every part of each lesson you read.**

- **Level:** 500 Level, first semester
- **Units:** 3
- **Status:** Elective
- **Option:** Option 2: Artificial Intelligence and Machine Learning Systems

## Topics

Read the topics in order. Under each topic is every part you read, in the order the lessons teach it, and each one links straight to it. Where a line says *worked examples*, start at the first one and work through them all.

1. **[[robotics/15-localisation-and-slam|Mobile robots: navigation, localisation and mapping]]**
   - [[robotics/15-localisation-and-slam#What localisation and SLAM are|What localisation and SLAM are]]
   - [[robotics/15-localisation-and-slam#Three related problems|Three related problems]]
   - [[robotics/15-localisation-and-slam#Localisation with a known map|Localisation with a known map]]
   - [[robotics/15-localisation-and-slam#Map representations|Map representations]]
   - [[robotics/15-localisation-and-slam#SLAM approaches|SLAM approaches]]
   - [[robotics/15-localisation-and-slam#Loop closure|Loop closure]]
   - [[robotics/15-localisation-and-slam#The main systems|The main systems]]
   - [[robotics/15-localisation-and-slam#Practical notes|Practical notes]]
2. **[[robotics/13-motion-planning|Path and motion planning]]**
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
3. **[[robotics/23-unmanned-aerial-vehicles|Unmanned aerial vehicles]]**
   - [[robotics/23-unmanned-aerial-vehicles#What an unmanned aerial vehicle is|What an unmanned aerial vehicle is]]
   - [[robotics/23-unmanned-aerial-vehicles#Three kinds of drone|Three kinds of drone]]
   - [[robotics/23-unmanned-aerial-vehicles#Four rotors, four movements|Four rotors, four movements]]
   - [[robotics/23-unmanned-aerial-vehicles#The force of a rotor|The force of a rotor]]
   - [[robotics/23-unmanned-aerial-vehicles#Worked example 1: holding still|Worked examples]] (2)
   - [[robotics/23-unmanned-aerial-vehicles#Leaning to move|Leaning to move]]
   - [[robotics/23-unmanned-aerial-vehicles#Worked example 3: a lean of 20 degrees|Worked example 3: a lean of 20 degrees]]
   - [[robotics/23-unmanned-aerial-vehicles#Who gives how much? Motor mixing|Who gives how much? Motor mixing]]
   - [[robotics/23-unmanned-aerial-vehicles#Worked example 4: lift the nose and turn|Worked example 4: lift the nose and turn]]
   - [[robotics/23-unmanned-aerial-vehicles#The loops that keep it up|The loops that keep it up]]
   - [[robotics/23-unmanned-aerial-vehicles#Worked example 5: holding a height|Worked example 5: holding a height]]
   - [[robotics/23-unmanned-aerial-vehicles#How long, and how far?|How long, and how far?]]
   - [[robotics/23-unmanned-aerial-vehicles#Worked example 6: can it come back?|Worked example 6: can it come back?]]
   - [[robotics/23-unmanned-aerial-vehicles#Flying so that nobody gets hurt|Flying so that nobody gets hurt]]
4. **[[robotics/24-swarm-robotics|Swarm robotics]]**
   - [[robotics/24-swarm-robotics#What swarm robotics is|What swarm robotics is]]
   - [[robotics/24-swarm-robotics#One robot, a fleet or a swarm?|One robot, a fleet or a swarm?]]
   - [[robotics/24-swarm-robotics#Three rules make a flock|Three rules make a flock]]
   - [[robotics/24-swarm-robotics#Worked example 1: one robot, one step|Worked example 1: one robot, one step]]
   - [[robotics/24-swarm-robotics#Agreeing without a leader|Agreeing without a leader]]
   - [[robotics/24-swarm-robotics#Worked example 2: three drones choose a direction|Worked example 2: three drones choose a direction]]
   - [[robotics/24-swarm-robotics#The same thing in code|The same thing in code]]
   - [[robotics/24-swarm-robotics#How many robots?|How many robots?]]
   - [[robotics/24-swarm-robotics#Worked example 3: the farm in one hour|Worked example 3: the farm in one hour]]
   - [[robotics/24-swarm-robotics#When more is worse|When more is worse]]
   - [[robotics/24-swarm-robotics#Worked example 4: 28, 100 or 150 drones?|Worked examples]] (2)
   - [[robotics/24-swarm-robotics#Who does what?|Who does what?]]
   - [[robotics/24-swarm-robotics#Worked example 6: an eager robot and a lazy one|Worked example 6: an eager robot and a lazy one]]
   - [[robotics/24-swarm-robotics#Leaving marks, and where swarms work|Leaving marks, and where swarms work]]
5. **[[robotics/22-mobile-manipulation|Mobile manipulation]]**
   - [[robotics/22-mobile-manipulation#What mobile manipulation is|What mobile manipulation is]]
   - [[robotics/22-mobile-manipulation#Counting the freedoms|Counting the freedoms]]
   - [[robotics/22-mobile-manipulation#Where is the hand?|Where is the hand?]]
   - [[robotics/22-mobile-manipulation#Worked example 1: facing the shelf|Worked examples]] (2)
   - [[robotics/22-mobile-manipulation#Where should it park?|Where should it park?]]
   - [[robotics/22-mobile-manipulation#Worked example 3: the top shelf|Worked example 3: the top shelf]]
   - [[robotics/22-mobile-manipulation#A small error at the wheels|A small error at the wheels]]
   - [[robotics/22-mobile-manipulation#Worked example 4: will the hand miss the book?|Worked example 4: will the hand miss the book?]]
   - [[robotics/22-mobile-manipulation#Will it fall over?|Will it fall over?]]
   - [[robotics/22-mobile-manipulation#Worked example 5: the heaviest load|Worked example 5: the heaviest load]]
   - [[robotics/22-mobile-manipulation#Who moves, the wheels or the arm?|Who moves, the wheels or the arm?]]
   - [[robotics/22-mobile-manipulation#Worked example 6: sharing half a metre a second|Worked example 6: sharing half a metre a second]]
   - [[robotics/22-mobile-manipulation#One book, from start to finish|One book, from start to finish]]
6. **[[robotics/11-robot-control|Control for positioning, tracking and impedance]]**
   - [[robotics/11-robot-control#What robot control is|What robot control is]]
   - [[robotics/11-robot-control#The cascade|The cascade]]
   - [[robotics/11-robot-control#Joint space vs Cartesian space|Joint space vs Cartesian space]]
   - [[robotics/11-robot-control#Trajectory generation|Trajectory generation]]
   - [[robotics/11-robot-control#What a manipulator adds|What a manipulator adds]]
   - [[robotics/11-robot-control#Compliance and interaction|Compliance and interaction]]
   - [[robotics/11-robot-control#Mobile robot control|Mobile robot control]]
   - [[robotics/11-robot-control#Visual servoing|Visual servoing]]
   - [[robotics/11-robot-control#What actually goes wrong|What actually goes wrong]]
7. **[[robotics/02-sensors-and-perception|Robot perception]]**
   - [[robotics/02-sensors-and-perception#What a sensor is|What a sensor is]]
   - [[robotics/02-sensors-and-perception#The two questions|The two questions]]
   - [[robotics/02-sensors-and-perception#Encoders|Encoders]]
   - [[robotics/02-sensors-and-perception#IMUs|IMUs]]
   - [[robotics/02-sensors-and-perception#Range and depth|Range and depth]]
   - [[robotics/02-sensors-and-perception#Cameras|Cameras]]
   - [[robotics/02-sensors-and-perception#Force and torque|Force and torque]]
   - [[robotics/02-sensors-and-perception#GPS and absolute positioning|GPS and absolute positioning]]
   - [[robotics/02-sensors-and-perception#The rules|The rules]]
8. **[[robotics/21-robot-vision-and-visual-servoing|Vision and visual servoing]]**
   - [[robotics/21-robot-vision-and-visual-servoing#What robot vision is|What robot vision is]]
   - [[robotics/21-robot-vision-and-visual-servoing#From the world to a pixel|From the world to a pixel]]
   - [[robotics/21-robot-vision-and-visual-servoing#Worked example 1: where does the mango appear?|Worked examples]] (2)
   - [[robotics/21-robot-vision-and-visual-servoing#How far away is it?|How far away is it?]]
   - [[robotics/21-robot-vision-and-visual-servoing#Worked example 3: depth from two cameras|Worked example 3: depth from two cameras]]
   - [[robotics/21-robot-vision-and-visual-servoing#Finding the mango in the picture|Finding the mango in the picture]]
   - [[robotics/21-robot-vision-and-visual-servoing#Worked example 4: the middle of a blob|Worked example 4: the middle of a blob]]
   - [[robotics/21-robot-vision-and-visual-servoing#When colour is not enough: learning to see|When colour is not enough: learning to see]]
   - [[robotics/21-robot-vision-and-visual-servoing#Look once, or keep looking?|Look once, or keep looking?]]
   - [[robotics/21-robot-vision-and-visual-servoing#Servoing on one page|Servoing on one page]]
   - [[robotics/21-robot-vision-and-visual-servoing#Worked example 5: one step of the loop|Worked examples]] (2)
   - [[robotics/21-robot-vision-and-visual-servoing#The same loop in code|The same loop in code]]
   - [[robotics/21-robot-vision-and-visual-servoing#What goes wrong|What goes wrong]]
9. **[[robotics/26-machine-learning-in-robotics|AI, machine learning and optimisation in advanced robotics]]**
   - [[robotics/26-machine-learning-in-robotics#What machine learning in robotics is|What machine learning in robotics is]]
   - [[robotics/26-machine-learning-in-robotics#Which part should learn?|Which part should learn?]]
   - [[robotics/26-machine-learning-in-robotics#Worked example 1: learning what the formula missed|Worked example 1: learning what the formula missed]]
   - [[robotics/26-machine-learning-in-robotics#Being shown: learning from demonstration|Being shown: learning from demonstration]]
   - [[robotics/26-machine-learning-in-robotics#Worked example 2: what do they agree on?|Worked example 2: what do they agree on?]]
   - [[robotics/26-machine-learning-in-robotics#Trying: what is a good result?|Trying: what is a good result?]]
   - [[robotics/26-machine-learning-in-robotics#Worked example 3: quick or careful?|Worked example 3: quick or careful?]]
   - [[robotics/26-machine-learning-in-robotics#Which grip is best?|Which grip is best?]]
   - [[robotics/26-machine-learning-in-robotics#Worked example 4: one grip, and one step of a longer job|Worked example 4: one grip, and one step of a longer job]]
   - [[robotics/26-machine-learning-in-robotics#The robot that finds its own grip|The robot that finds its own grip]]
   - [[robotics/26-machine-learning-in-robotics#Practising in a dream|Practising in a dream]]
   - [[robotics/26-machine-learning-in-robotics#Worked example 5: how long is the practice?|Worked example 5: how long is the practice?]]
   - [[robotics/26-machine-learning-in-robotics#Tuning: optimisation by trying|Tuning: optimisation by trying]]
   - [[robotics/26-machine-learning-in-robotics#Worked example 6: one step downhill|Worked example 6: one step downhill]]
   - [[robotics/26-machine-learning-in-robotics#Is it really good? Test it honestly|Is it really good? Test it honestly]]

## Whole papers and mock exams

For timed practice, sit a whole paper closed-book, then mark it with the worked answers.

- [[unilag-ccmas-systems-engineering/500l/lag-ssg-561-mock-exam-1|Mock Exam 1: a drone that sprays beans, towels in a hotel, and robots that agree]]
- [[unilag-ccmas-systems-engineering/500l/lag-ssg-561-mock-exam-2|Mock Exam 2: a pipeline in the wind, a robot that may fall over, and boats on a lagoon]]
- [[unilag-ccmas-systems-engineering/500l/lag-ssg-561-mock-exam-3|Mock Exam 3: a map that closes, a child lost in a forest, and wheels that slip]]

## About this page

The details come from the University of Lagos Department of Systems Engineering student handbook for the B.Eng. Systems Engineering programme (2024–2026), which follows the CCMAS curriculum. Where one line of the course content named several topics, they are split or grouped so each line stands alone, and the topics are listed in the order you learn them. A topic whose lesson isn't written yet opens its Coming soon page.

Back to [[unilag-ccmas-systems-engineering/index|all courses]].
