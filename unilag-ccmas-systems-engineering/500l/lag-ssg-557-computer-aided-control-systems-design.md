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
   - [[control-theory/01-what-control-theory-is-1#Worked example 1: a boat, open loop against closed loop on a current|Worked examples]] (6): start at the first and work through all 6
2. **[[control-theory/48-digital-control-1|Digital control with MATLAB and Simulink]]**
   - [[control-theory/48-digital-control-1#What digital control is|What digital control is]]
   - [[control-theory/48-digital-control-1#Effect 1: the hold adds delay|Effect 1: the hold adds delay]]
   - [[control-theory/48-digital-control-1#Effect 2: aliasing|Effect 2: aliasing]]
   - [[control-theory/48-digital-control-1#Effect 3: quantisation|Effect 3: quantisation]]
   - [[control-theory/48-digital-control-1#Choosing the sample rate|Choosing the sample rate]]
   - [[control-theory/48-digital-control-1#Too slow, too fast, and jitter|Too slow, too fast, and jitter]]
   - [[control-theory/48-digital-control-1#The z-transform|The z-transform]]
   - [[control-theory/48-digital-control-1#Discrete stability|Discrete stability]]
   - [[control-theory/48-digital-control-1#The discrete stability test|The discrete stability test]]
   - [[control-theory/48-digital-control-1#Worked example 1: where do the poles land?|Worked examples]] (8): start at the first and work through all 8
   - [[control-theory/48-digital-control-1#Runnable check: pole maps and one alias|Runnable check: pole maps and one alias]]
3. **[[control-theory/46-lqr|Linear quadratic regulators]]**
   - [[control-theory/46-lqr#What LQR is|What LQR is]]
   - [[control-theory/46-lqr#The LQR solution|The LQR solution]]
   - [[control-theory/46-lqr#A scalar LQR on the car|A scalar LQR on the car]]
   - [[control-theory/46-lqr#Choosing Q and R|Choosing Q and R]]
   - [[control-theory/46-lqr#The tuning loop|The tuning loop]]
   - [[control-theory/46-lqr#Why it beats pole placement|Why it beats pole placement]]
   - [[control-theory/46-lqr#Worked example 1: an unstable scalar plant|Worked examples]] (8): start at the first and work through all 8
   - [[control-theory/46-lqr#Runnable check: the unstable scalar LQR, simulated|Runnable check: the unstable scalar LQR, simulated]]
4. **[[control-theory/47-lqg-and-mpc|The linear quadratic Gaussian regulator]]**
   - [[control-theory/47-lqg-and-mpc#What LQG and MPC are|What LQG and MPC are]]
   - [[control-theory/47-lqg-and-mpc#LQG and the loss of margins|LQG and the loss of margins]]
   - [[control-theory/47-lqg-and-mpc#What to do about LQG|What to do about LQG]]
   - [[control-theory/47-lqg-and-mpc#LQR variants|LQR variants]]
   - [[control-theory/47-lqg-and-mpc#Model predictive control|Model predictive control]]
   - [[control-theory/47-lqg-and-mpc#Constraints are the whole point|Constraints are the whole point]]
   - [[control-theory/47-lqg-and-mpc#What MPC costs|What MPC costs]]
   - [[control-theory/47-lqg-and-mpc#Practical guidance|Practical guidance]]
   - [[control-theory/47-lqg-and-mpc#Worked example 1: three plans priced by hand|Worked examples]] (6): start at the first and work through all 6
   - [[control-theory/47-lqg-and-mpc#Runnable check: price candidate first moves|Runnable check: price candidate first moves]]
5. **[[control-theory/68-h2-and-h-infinity-control|H-infinity and H2 optimisation and performance tests]]**
6. **[[control-theory/20-sensitivity-to-parameter-changes|Sensitivity and robust stability]]**
   - [[control-theory/20-sensitivity-to-parameter-changes#What sensitivity to parameter changes is|What sensitivity to parameter changes is]]
   - [[control-theory/20-sensitivity-to-parameter-changes#The two functions, derived|The two functions, derived]]
   - [[control-theory/20-sensitivity-to-parameter-changes#Worked example 1: S and T at several frequencies|Worked examples]] (10): start at the first and work through all 10
   - [[control-theory/20-sensitivity-to-parameter-changes#Runnable check: S and T from the formula|Runnable check: S and T from the formula]]
7. **[[control-theory/33-state-space-1|MIMO systems]]**
   - [[control-theory/33-state-space-1#What state space is|What state space is]]
   - [[control-theory/33-state-space-1#What "state" really means|What "state" really means]]
   - [[control-theory/33-state-space-1#The suspension in state space|The suspension in state space]]
   - [[control-theory/33-state-space-1#Watching the state move|Watching the state move]]
   - [[control-theory/33-state-space-1#Many coordinate choices, one system|Many coordinate choices, one system]]
   - [[control-theory/33-state-space-1#Why bother|Why bother]]
   - [[control-theory/33-state-space-1#Many inputs and outputs|Many inputs and outputs]]
   - [[control-theory/33-state-space-1#Worked example 1: a fresh mass, spring and damper in matrices|Worked examples]] (6): start at the first and work through all 6
   - [[control-theory/33-state-space-1#Runnable check: step the state equation|Runnable check: step the state equation]]
8. **[[control-theory/29-nyquist-1|Asymptotic stability and the Nyquist criterion]]**
   - [[control-theory/29-nyquist-1#What the Nyquist plot is|What the Nyquist plot is]]
   - [[control-theory/29-nyquist-1#Why the point −1|Why the point −1]]
   - [[control-theory/29-nyquist-1#The criterion|The criterion]]
   - [[control-theory/29-nyquist-1#The two cases in practice|The two cases in practice]]
   - [[control-theory/29-nyquist-1#Our loop on a Nyquist plot|Our loop on a Nyquist plot]]
   - [[control-theory/29-nyquist-1#Reading margins off the plot|Reading margins off the plot]]
   - [[control-theory/29-nyquist-1#Margins can lie|Margins can lie]]
   - [[control-theory/29-nyquist-1#What a good $M_s$ guarantees|What a good $M_s$ guarantees]]
   - [[control-theory/29-nyquist-1#Worked example 1: counting encirclements on a fresh contour|Worked examples]] (6): start at the first and work through all 6
   - [[control-theory/29-nyquist-1#Runnable check: count the wraps by winding|Runnable check: count the wraps by winding]]
9. **[[control-theory/69-intelligent-controllers|Intelligent controllers]]**

## About this page

The details come from the University of Lagos Department of Systems Engineering student handbook for the B.Eng. Systems Engineering programme (2024–2026), which follows the CCMAS curriculum. Where one line of the course content named several topics, they are split or grouped so each line stands alone, and the topics are listed in the order you learn them. A topic whose lesson isn't written yet opens its Coming soon page.

Back to [[unilag-ccmas-systems-engineering/index|all courses]].
