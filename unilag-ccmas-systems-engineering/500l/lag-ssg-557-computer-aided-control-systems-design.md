---
id: f794492a-7930-458c-91b2-e6e16177cf68
kind: guide
---

# LAG-SSG 557: Computer Aided Control Systems Design

**This page is the contents of LAG-SSG 557: every topic in the course content, the lessons that teach it, and every part of each lesson you read.**

- **Level:** 500 Level, first semester
- **Units:** 3
- **Status:** Elective
- **Option:** Option 4: Electronics and Control Systems

## Topics

Read the topics in order. Under each topic is every part you read, in the order the lessons teach it, and each one links straight to it. Where a line says *worked examples*, start at the first one and work through them all.

1. **[[control-theory/01-what-control-theory-is-1|Applied control systems engineering and design]]**
   - [[control-theory/01-what-control-theory-is-1#What control theory is|What control theory is]]
   - [[control-theory/01-what-control-theory-is-1#Open loop: decide, apply, hope|Open loop: decide, apply, hope]]
   - [[control-theory/01-what-control-theory-is-1#Closed loop: measure, compare, correct|Closed loop: measure, compare, correct]]
   - [[control-theory/01-what-control-theory-is-1#The cruise control on a hill: the setup|The cruise control on a hill: the setup]]
   - [[control-theory/01-what-control-theory-is-1#The cruise control on a hill: what happens|The cruise control on a hill: what happens]]
   - [[control-theory/01-what-control-theory-is-1#What feedback buys you: disturbances and a wrong model|What feedback buys you: disturbances and a wrong model]]
   - [[control-theory/01-what-control-theory-is-1#What feedback buys you: unstable plants and faster ones|What feedback buys you: unstable plants and faster ones]]
   - [[control-theory/01-what-control-theory-is-1#Worked example 1: a boat, open loop against closed loop on a current|Worked examples]] (6)
2. **[[control-theory/82-digital-control-1|Digital control with MATLAB and Simulink]]**
   - [[control-theory/82-digital-control-1#What digital control is|What digital control is]]
   - [[control-theory/82-digital-control-1#Effect 1: the hold adds delay|Effect 1: the hold adds delay]]
   - [[control-theory/82-digital-control-1#Effect 2: aliasing|Effect 2: aliasing]]
   - [[control-theory/82-digital-control-1#Effect 3: quantisation|Effect 3: quantisation]]
   - [[control-theory/82-digital-control-1#Choosing the sample rate|Choosing the sample rate]]
   - [[control-theory/82-digital-control-1#Too slow, too fast, and jitter|Too slow, too fast, and jitter]]
   - [[control-theory/82-digital-control-1#The z-transform|The z-transform]]
   - [[control-theory/82-digital-control-1#Discrete stability|Discrete stability]]
   - [[control-theory/82-digital-control-1#The discrete stability test|The discrete stability test]]
3. **[[control-theory/78-lqr-1|Linear quadratic regulators]]**
   - [[control-theory/78-lqr-1#What LQR is|What LQR is]]
   - [[control-theory/78-lqr-1#The LQR solution|The LQR solution]]
   - [[control-theory/78-lqr-1#A scalar LQR on the car|A scalar LQR on the car]]
   - [[control-theory/78-lqr-1#Choosing Q and R|Choosing Q and R]]
   - [[control-theory/78-lqr-1#The tuning loop|The tuning loop]]
   - [[control-theory/78-lqr-1#Why it beats pole placement|Why it beats pole placement]]
4. **[[control-theory/80-lqg-and-mpc-1|The linear quadratic Gaussian regulator]]**
   - [[control-theory/80-lqg-and-mpc-1#What LQG and MPC are|What LQG and MPC are]]
   - [[control-theory/80-lqg-and-mpc-1#LQG and the loss of margins|LQG and the loss of margins]]
   - [[control-theory/80-lqg-and-mpc-1#What to do about LQG|What to do about LQG]]
   - [[control-theory/80-lqg-and-mpc-1#LQR variants|LQR variants]]
   - [[control-theory/80-lqg-and-mpc-1#Model predictive control|Model predictive control]]
   - [[control-theory/80-lqg-and-mpc-1#Constraints are the whole point|Constraints are the whole point]]
   - [[control-theory/80-lqg-and-mpc-1#What MPC costs|What MPC costs]]
   - [[control-theory/80-lqg-and-mpc-1#Practical guidance|Practical guidance]]
5. **[[control-theory/118-h2-and-h-infinity-control|H-infinity and H2 optimisation and performance tests]]**
   - [[control-theory/118-h2-and-h-infinity-control#What H2 and H-infinity control are|What H2 and H-infinity control are]]
   - [[control-theory/118-h2-and-h-infinity-control#The panel in the wind|The panel in the wind]]
   - [[control-theory/118-h2-and-h-infinity-control#Two sizes of one curve|Two sizes of one curve]]
   - [[control-theory/118-h2-and-h-infinity-control#The two norms on one page|The two norms on one page]]
   - [[control-theory/118-h2-and-h-infinity-control#Worked example 1: a system with one state|Worked examples]] (2)
   - [[control-theory/118-h2-and-h-infinity-control#What each norm promises|What each norm promises]]
   - [[control-theory/118-h2-and-h-infinity-control#The cold room: what we pay for|The cold room: what we pay for]]
   - [[control-theory/118-h2-and-h-infinity-control#Worked example 3: the best K for H2|Worked examples]] (2)
   - [[control-theory/118-h2-and-h-infinity-control#Two designers, one cold room|Two designers, one cold room]]
   - [[control-theory/118-h2-and-h-infinity-control#How the computer finds the best peak|How the computer finds the best peak]]
   - [[control-theory/118-h2-and-h-infinity-control#Performance tests on one page|Performance tests on one page]]
   - [[control-theory/118-h2-and-h-infinity-control#Worked example 5: is this loop good enough?|Worked example 5: is this loop good enough?]]
   - [[control-theory/118-h2-and-h-infinity-control#The same loop at other frequencies|The same loop at other frequencies]]
6. **[[control-theory/30-sensitivity-to-parameter-changes-1|Sensitivity and robust stability]]**
   - [[control-theory/30-sensitivity-to-parameter-changes-1#What sensitivity to parameter changes is|What sensitivity to parameter changes is]]
   - [[control-theory/30-sensitivity-to-parameter-changes-1#The two functions, derived|The two functions, derived]]
   - [[control-theory/30-sensitivity-to-parameter-changes-1#Worked example 1: S and T at several frequencies|Worked examples]] (4)
7. **[[control-theory/56-state-space-1|MIMO systems]]**
   - [[control-theory/56-state-space-1#What state space is|What state space is]]
   - [[control-theory/56-state-space-1#What "state" really means|What "state" really means]]
   - [[control-theory/56-state-space-1#The suspension in state space|The suspension in state space]]
   - [[control-theory/56-state-space-1#Watching the state move|Watching the state move]]
   - [[control-theory/56-state-space-1#Many coordinate choices, one system|Many coordinate choices, one system]]
   - [[control-theory/56-state-space-1#Why bother|Why bother]]
   - [[control-theory/56-state-space-1#Many inputs and outputs|Many inputs and outputs]]
   - [[control-theory/56-state-space-1#Worked example 1: a fresh mass, spring and damper in matrices|Worked examples]] (6)
   - [[control-theory/56-state-space-1#Runnable check: step the state equation|Runnable check: step the state equation]]
8. **[[control-theory/49-nyquist-1|Asymptotic stability and the Nyquist criterion]]**
   - [[control-theory/49-nyquist-1#What the Nyquist plot is|What the Nyquist plot is]]
   - [[control-theory/49-nyquist-1#Why the point −1|Why the point −1]]
   - [[control-theory/49-nyquist-1#The criterion|The criterion]]
   - [[control-theory/49-nyquist-1#The two cases in practice|The two cases in practice]]
   - [[control-theory/49-nyquist-1#Our loop on a Nyquist plot|Our loop on a Nyquist plot]]
   - [[control-theory/49-nyquist-1#Reading margins off the plot|Reading margins off the plot]]
   - [[control-theory/49-nyquist-1#Margins can lie|Margins can lie]]
   - [[control-theory/49-nyquist-1#What a good $M_s$ guarantees|What a good $M_s$ guarantees]]
9. **[[control-theory/119-intelligent-controllers|Intelligent controllers]]**
   - [[control-theory/119-intelligent-controllers#What an intelligent controller is|What an intelligent controller is]]
   - [[control-theory/119-intelligent-controllers#Words that overlap|Words that overlap]]
   - [[control-theory/119-intelligent-controllers#Fuzzy control on one page|Fuzzy control on one page]]
   - [[control-theory/119-intelligent-controllers#Worked example 1: the oil is at 168 °C|Worked example 1: the oil is at 168 °C]]
   - [[control-theory/119-intelligent-controllers#What did we really build?|What did we really build?]]
   - [[control-theory/119-intelligent-controllers#Worked example 2: two inputs|Worked examples]] (2)
   - [[control-theory/119-intelligent-controllers#The fryer in code|The fryer in code]]
   - [[control-theory/119-intelligent-controllers#Neural control: copying her hand|Neural control: copying her hand]]
   - [[control-theory/119-intelligent-controllers#Worked example 4: one step of learning|Worked example 4: one step of learning]]
   - [[control-theory/119-intelligent-controllers#Genetic algorithms: breeding a good controller|Genetic algorithms: breeding a good controller]]
   - [[control-theory/119-intelligent-controllers#Worked example 5: who becomes a parent?|Worked example 5: who becomes a parent?]]
   - [[control-theory/119-intelligent-controllers#The rest of the family|The rest of the family]]
   - [[control-theory/119-intelligent-controllers#When to use one, and how to keep it safe|When to use one, and how to keep it safe]]

## Whole papers and mock exams

For timed practice, sit a whole paper closed-book, then mark it with the worked answers.

- [[unilag-ccmas-systems-engineering/500l/lag-ssg-557-mock-exam-1|Mock Exam 1: a tank on a roof, a balloon that runs away, and a fan that understands warm]]
- [[unilag-ccmas-systems-engineering/500l/lag-ssg-557-mock-exam-2|Mock Exam 2: a window left open, a footbridge in the wind, and water for the farm]]
- [[unilag-ccmas-systems-engineering/500l/lag-ssg-557-mock-exam-3|Mock Exam 3: two taps in a shower, a slow network, and breeding gains]]

## About this page

The details come from the University of Lagos Department of Systems Engineering student handbook for the B.Eng. Systems Engineering programme (2024–2026), which follows the CCMAS curriculum. Where one line of the course content named several topics, they are split or grouped so each line stands alone, and the topics are listed in the order you learn them. A topic whose lesson isn't written yet opens its Coming soon page.

Back to [[unilag-ccmas-systems-engineering/index|all courses]].
