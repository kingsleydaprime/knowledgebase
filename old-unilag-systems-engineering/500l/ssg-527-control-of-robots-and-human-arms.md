---
id: db450882-0fd9-4eaf-8e3a-0cc7329638b4
kind: guide
---

# SSG 527: Control of Robots and Human Arms

**This page is the contents of SSG 527: every topic in the course outline, the lessons that teach it, and every part of each lesson you read.**

- **Level:** 500 Level, second semester
- **Units:** 2
- **Status:** Elective (Artificial Intelligence and Mechatronics, with SSG 528 as the alternative)

## Topics

Read the topics in order. Under each topic is every part you read, in the order the lessons teach it, and each one links straight to it. Where a line says *worked examples*, start at the first one and work through them all.

1. **[[mechatronics/29-serial-and-parallel-manipulators|Robot arm design]]**
   - [[mechatronics/29-serial-and-parallel-manipulators#Serial manipulators: strengths|Serial manipulators]]
   - [[mechatronics/29-serial-and-parallel-manipulators#Serial manipulators: challenges|Serial manipulators: challenges]]
   - [[mechatronics/29-serial-and-parallel-manipulators#Why serial errors add up|Why serial errors add up]]
   - [[mechatronics/29-serial-and-parallel-manipulators#Worked example 1: worst-case tip error, three links (fresh numbers)|Worked examples]] (3)
   - [[mechatronics/29-serial-and-parallel-manipulators#Parallel manipulators: strengths|Parallel manipulators]]
   - [[mechatronics/29-serial-and-parallel-manipulators#Parallel manipulators: challenges|Parallel manipulators: challenges]]
   - [[mechatronics/29-serial-and-parallel-manipulators#Choosing between them|Choosing between them]]
   - [[mechatronics/29-serial-and-parallel-manipulators#Limits: error sketches, not error budgets|Limits: error sketches, not error budgets]]
2. **[[robotics/03-actuators-and-motion|Robot actuation]]**
   - [[robotics/03-actuators-and-motion#Brushless|Brushed and brushless DC motors]]
   - [[robotics/03-actuators-and-motion#Steppers|Steppers]]
   - [[robotics/03-actuators-and-motion#Servos|Steppers and servos]]
   - [[robotics/03-actuators-and-motion#Gearing|Gearing]]
   - [[robotics/03-actuators-and-motion#Drivers|Drivers]]
   - [[robotics/03-actuators-and-motion#Power|Power]]
   - [[robotics/03-actuators-and-motion#From command to motion|From command to motion]]
3. **[[robotics/09-dynamics|Identifying actuator dynamics]]**
   - [[robotics/09-dynamics#The equation of motion|The equation of motion]]
   - [[robotics/09-dynamics#Two directions|Two directions]]
   - [[robotics/09-dynamics#Two formulations|Two formulations]]
   - [[robotics/09-dynamics#Model-based control|Model-based control]]
   - [[robotics/09-dynamics#Force and impedance control|Force and impedance control]]
   - [[robotics/09-dynamics#Identification|Identification]]
   - [[robotics/09-dynamics#Practical notes|Practical notes]]
4. **[[robotics/09-dynamics|Identifying joint dynamics]]**
   - [[robotics/09-dynamics#The equation of motion|The equation of motion]]
   - [[robotics/09-dynamics#Two directions|Two directions]]
   - [[robotics/09-dynamics#Two formulations|Two formulations]]
   - [[robotics/09-dynamics#Model-based control|Model-based control]]
   - [[robotics/09-dynamics#Force and impedance control|Force and impedance control]]
   - [[robotics/09-dynamics#Identification|Identification]]
   - [[robotics/09-dynamics#Practical notes|Practical notes]]
5. **[[robotics/09-dynamics|Inertial parameter estimation]]**
   - [[robotics/09-dynamics#The equation of motion|The equation of motion]]
   - [[robotics/09-dynamics#Two directions|Two directions]]
   - [[robotics/09-dynamics#Two formulations|Two formulations]]
   - [[robotics/09-dynamics#Model-based control|Model-based control]]
   - [[robotics/09-dynamics#Force and impedance control|Force and impedance control]]
   - [[robotics/09-dynamics#Identification|Identification]]
   - [[robotics/09-dynamics#Practical notes|Practical notes]]
6. **[[robotics/09-dynamics|Model-based position control]]**
   - [[robotics/09-dynamics#The equation of motion|The equation of motion]]
   - [[robotics/09-dynamics#Two directions|Two directions]]
   - [[robotics/09-dynamics#Two formulations|Two formulations]]
   - [[robotics/09-dynamics#Model-based control|Model-based control]]
   - [[robotics/09-dynamics#Force and impedance control|Force and impedance control]]
   - [[robotics/09-dynamics#Identification|Identification]]
   - [[robotics/09-dynamics#Practical notes|Practical notes]]
7. **[[robotics/09-dynamics|Model-based force control]]**
   - [[robotics/09-dynamics#The equation of motion|The equation of motion]]
   - [[robotics/09-dynamics#Two directions|Two directions]]
   - [[robotics/09-dynamics#Two formulations|Two formulations]]
   - [[robotics/09-dynamics#Model-based control|Model-based control]]
   - [[robotics/09-dynamics#Force and impedance control|Force and impedance control]]
   - [[robotics/09-dynamics#Identification|Identification]]
   - [[robotics/09-dynamics#Practical notes|Practical notes]]
8. **[[robotics/10-kinematic-calibration|Kinematic calibration]]**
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
9. **[[robotics/11-robot-control|Teleoperation]]**
   - [[robotics/11-robot-control#The cascade|The control cascade]]
   - [[robotics/11-robot-control#Joint space vs Cartesian space|Joint space and Cartesian space]]
   - [[robotics/11-robot-control#Trajectory generation|Trajectory generation]]
   - [[robotics/11-robot-control#What a manipulator adds|What a manipulator adds]]
   - [[robotics/11-robot-control#Compliance and interaction|Compliance and interaction]]
   - [[robotics/11-robot-control#Mobile robot control|Mobile robot control]]
   - [[robotics/11-robot-control#Visual servoing|Visual servoing]]
   - [[robotics/11-robot-control#What actually goes wrong|What actually goes wrong]]
10. **[[robotics/12-human-operator-dynamics|Human operator dynamics]]**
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

## Whole papers and mock exams

For timed practice, sit a whole paper closed-book, then mark it with the worked answers.

- [[old-unilag-systems-engineering/500l/ssg-527-mock-exam-1|Mock Exam 1: holes in a board, a crane on a screen and a tray]]
- [[old-unilag-systems-engineering/500l/ssg-527-mock-exam-2|Mock Exam 2: errors at the tip, a surgeon's hand and a robot in a mine]]
- [[old-unilag-systems-engineering/500l/ssg-527-mock-exam-3|Mock Exam 3: weighing a link, an underwater robot and a polishing pad]]

## About this page

The details come from the old UNILAG B.Sc. Systems Engineering curriculum. Where one line of the outline named several topics, each one is listed on its own. The topics are listed in the order you learn them, which is not always the order of the official outline. A topic whose lesson isn't written yet opens its Coming soon page. A topic marked *coming soon* gets its parts listed once its lesson is written. *(Asked in past papers)* is only shown where a question bank has a question on it.

Back to [[old-unilag-systems-engineering/index|all courses]].
