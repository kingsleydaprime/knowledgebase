---
id: 2d420e53-4ac0-489b-8b7a-451c5466a365
kind: guide
---

# LAG-SSG 556: Control of Robots and Human Arms

**This page is the contents of LAG-SSG 556: every topic in the course content, the lessons that teach it, and every part of each lesson you read.**

- **Level:** 500 Level, second semester
- **Units:** 2
- **Status:** Elective
- **Option:** Option 2: Artificial Intelligence and Machine Learning Systems

## Topics

Read the topics in order. Under each topic is every part you read, in the order the lessons teach it, and each one links straight to it. Where a line says *worked examples*, start at the first one and work through them all.

1. **[[mechatronics/29-serial-and-parallel-manipulators|Robot actuation and arm design]]**
   - [[mechatronics/29-serial-and-parallel-manipulators#What a manipulator is|What a manipulator is]]
   - [[mechatronics/29-serial-and-parallel-manipulators#The two builds side by side|The two builds side by side]]
   - [[mechatronics/29-serial-and-parallel-manipulators#Serial manipulators: strengths|Serial manipulators: strengths]]
   - [[mechatronics/29-serial-and-parallel-manipulators#Serial manipulators: challenges|Serial manipulators: challenges]]
   - [[mechatronics/29-serial-and-parallel-manipulators#Why serial errors add up|Why serial errors add up]]
   - [[mechatronics/29-serial-and-parallel-manipulators#Worked example 1: worst-case tip error, three links (fresh numbers)|Worked examples]] (3)
   - [[mechatronics/29-serial-and-parallel-manipulators#Parallel manipulators: strengths|Parallel manipulators: strengths]]
   - [[mechatronics/29-serial-and-parallel-manipulators#Parallel manipulators: challenges|Parallel manipulators: challenges]]
   - [[mechatronics/29-serial-and-parallel-manipulators#Choosing between them|Choosing between them]]
2. **[[robotics/03-actuators-and-motion|Actuator and joint dynamics; mass, inertia and centre of mass]]**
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
3. **[[robotics/09-dynamics|Lagrangian mechanics: the Euler-Lagrange and Newton-Euler equations]]**
   - [[robotics/09-dynamics#What dynamics is|What dynamics is]]
   - [[robotics/09-dynamics#Kinematics vs dynamics|Kinematics vs dynamics]]
   - [[robotics/09-dynamics#The equation of motion|The equation of motion]]
   - [[robotics/09-dynamics#Two directions|Two directions]]
   - [[robotics/09-dynamics#Two formulations|Two formulations]]
   - [[robotics/09-dynamics#Model-based control|Model-based control]]
   - [[robotics/09-dynamics#Force and impedance control|Force and impedance control]]
   - [[robotics/09-dynamics#Identification|Identification]]
   - [[robotics/09-dynamics#Practical notes|Practical notes]]
4. **[[robotics/10-kinematic-calibration|Kinematic calibration and inertial parameter estimation]]**
   - [[robotics/10-kinematic-calibration#What kinematic calibration is|What kinematic calibration is]]
   - [[robotics/10-kinematic-calibration#Accurate or only repeatable?|Accurate or only repeatable?]]
   - [[robotics/10-kinematic-calibration#Worked example 1: what can calibration fix?|Worked example 1: what can calibration fix?]]
   - [[robotics/10-kinematic-calibration#Where do the errors come from?|Where do the errors come from?]]
   - [[robotics/10-kinematic-calibration#Calibration on one page|Calibration on one page]]
   - [[robotics/10-kinematic-calibration#How do we measure the hand?|How do we measure the hand?]]
   - [[robotics/10-kinematic-calibration#Worked example 2: one link, two unknowns|Worked examples]] (2)
   - [[robotics/10-kinematic-calibration#Listening to every measurement|Listening to every measurement]]
   - [[robotics/10-kinematic-calibration#Worked example 4: a shoulder that isn't at zero|Worked examples]] (2)
   - [[robotics/10-kinematic-calibration#Did it work?|Did it work?]]
   - [[robotics/10-kinematic-calibration#Which poses should we measure?|Which poses should we measure?]]
   - [[robotics/10-kinematic-calibration#The same sums in code|The same sums in code]]
5. **[[robotics/11-robot-control|Model-based position and force control; joint space against Cartesian space]]**
   - [[robotics/11-robot-control#What robot control is|What robot control is]]
   - [[robotics/11-robot-control#The cascade|The cascade]]
   - [[robotics/11-robot-control#Joint space vs Cartesian space|Joint space vs Cartesian space]]
   - [[robotics/11-robot-control#Trajectory generation|Trajectory generation]]
   - [[robotics/11-robot-control#What a manipulator adds|What a manipulator adds]]
   - [[robotics/11-robot-control#Compliance and interaction|Compliance and interaction]]
   - [[robotics/11-robot-control#Mobile robot control|Mobile robot control]]
   - [[robotics/11-robot-control#Visual servoing|Visual servoing]]
   - [[robotics/11-robot-control#What actually goes wrong|What actually goes wrong]]
6. **[[robotics/13-motion-planning|Trajectory planning and control]]**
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
7. **[[robotics/12-human-operator-dynamics|Human operator dynamics and teleoperation]]**
   - [[robotics/12-human-operator-dynamics#What human operator dynamics is|What human operator dynamics is]]
   - [[robotics/12-human-operator-dynamics#What is inside the person?|What is inside the person?]]
   - [[robotics/12-human-operator-dynamics#People change to suit the machine|People change to suit the machine]]
   - [[robotics/12-human-operator-dynamics#The margin on one page|The margin on one page]]
   - [[robotics/12-human-operator-dynamics#Worked example 1: Ngozi beside the robot|Worked examples]] (3)
   - [[robotics/12-human-operator-dynamics#The same loop in code|The same loop in code]]
   - [[robotics/12-human-operator-dynamics#The arm that holds the stick|The arm that holds the stick]]
   - [[robotics/12-human-operator-dynamics#Worked example 4: a relaxed grip and a tight one|Worked example 4: a relaxed grip and a tight one]]
   - [[robotics/12-human-operator-dynamics#How long does a reach take?|How long does a reach take?]]
   - [[robotics/12-human-operator-dynamics#Worked example 5: a valve and a small switch|Worked example 5: a valve and a small switch]]
   - [[robotics/12-human-operator-dynamics#Helping the operator|Helping the operator]]
   - [[robotics/12-human-operator-dynamics#What the model leaves out|What the model leaves out]]
8. **[[biomechanics/08-the-human-arm|The human arm: anatomy, joints, biomechanics and muscles]]**
   - [[biomechanics/08-the-human-arm#What the human arm is|What the human arm is]]
   - [[biomechanics/08-the-human-arm#The bones are the links|The bones are the links]]
   - [[biomechanics/08-the-human-arm#The joints and their seven freedoms|The joints and their seven freedoms]]
   - [[biomechanics/08-the-human-arm#The spare freedom|The spare freedom]]
   - [[biomechanics/08-the-human-arm#Muscles come in pairs|Muscles come in pairs]]
   - [[biomechanics/08-the-human-arm#How hard can a muscle pull?|How hard can a muscle pull?]]
   - [[biomechanics/08-the-human-arm#Forces in the arm on one page|Forces in the arm on one page]]
   - [[biomechanics/08-the-human-arm#Worked example 1: Musa holds a keg|Worked examples]] (5)
   - [[biomechanics/08-the-human-arm#The human arm against a robot arm|The human arm against a robot arm]]
   - [[biomechanics/08-the-human-arm#What the model leaves out|What the model leaves out]]
9. **[[robotics/25-human-robot-interaction|Human-robot interaction: shared control, haptic feedback and motion capture]]**
   - [[robotics/25-human-robot-interaction#What human-robot interaction is|What human-robot interaction is]]
   - [[robotics/25-human-robot-interaction#How close is close?|How close is close?]]
   - [[robotics/25-human-robot-interaction#Keeping apart: the protective distance|Keeping apart: the protective distance]]
   - [[robotics/25-human-robot-interaction#Worked example 1: how far must they stay apart?|Worked example 1: how far must they stay apart?]]
   - [[robotics/25-human-robot-interaction#When they touch: the force of a knock|When they touch: the force of a knock]]
   - [[robotics/25-human-robot-interaction#Worked example 2: how fast may it move?|Worked example 2: how fast may it move?]]
   - [[robotics/25-human-robot-interaction#Sharing the control|Sharing the control]]
   - [[robotics/25-human-robot-interaction#Worked example 3: a wheelchair at a door|Worked examples]] (2)
   - [[robotics/25-human-robot-interaction#Haptics: feeling what isn't there|Haptics: feeling what isn't there]]
   - [[robotics/25-human-robot-interaction#Worked example 5: why a virtual wall can buzz|Worked example 5: why a virtual wall can buzz]]
   - [[robotics/25-human-robot-interaction#Motion capture: how the robot knows what you do|Motion capture: how the robot knows what you do]]
   - [[robotics/25-human-robot-interaction#Worked example 6: three dots make an angle|Worked example 6: three dots make an angle]]
   - [[robotics/25-human-robot-interaction#From your arm to the robot's arm|From your arm to the robot's arm]]
   - [[robotics/25-human-robot-interaction#What people need from a robot|What people need from a robot]]
10. **[[robotics/21-robot-vision-and-visual-servoing|Robot vision, machine learning and manipulation]]**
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

- [[unilag-ccmas-systems-engineering/500l/lag-ssg-556-mock-exam-1|Mock Exam 1: a car battery, two eyes on a drone, and a robot in a corridor]]
- [[unilag-ccmas-systems-engineering/500l/lag-ssg-556-mock-exam-2|Mock Exam 2: a new forearm, a bakery robot with a knife, and a tree that finds a gap]]
- [[unilag-ccmas-systems-engineering/500l/lag-ssg-556-mock-exam-3|Mock Exam 3: an arm that slides, a stop button, and a drill held out to the side]]

## About this page

The details come from the University of Lagos Department of Systems Engineering student handbook for the B.Eng. Systems Engineering programme (2024–2026), which follows the CCMAS curriculum. Where one line of the course content named several topics, they are split or grouped so each line stands alone, and the topics are listed in the order you learn them. A topic whose lesson isn't written yet opens its Coming soon page.

Back to [[unilag-ccmas-systems-engineering/index|all courses]].
