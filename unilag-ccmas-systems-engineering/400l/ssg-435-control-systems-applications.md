---
id: 1b93f654-ea71-427f-ab67-9df66fc8b399
kind: guide
---

# SSG 435: Control Systems & Applications

**This page is the contents of SSG 435: every topic in the course content, the lessons that teach it, and every part of each lesson you read.**

- **Level:** 400 Level, first semester
- **Units:** 3
- **Status:** Elective

## Topics

Read the topics in order. Under each topic is every part you read, in the order the lessons teach it, and each one links straight to it. Where a line says *worked examples*, start at the first one and work through them all.

1. **[[control-theory/42-optimal-control-1|Optimum systems control problems in engineering]]**
   - [[control-theory/42-optimal-control-1#What optimal control is|What optimal control is]]
   - [[control-theory/42-optimal-control-1#The standard performance indices|The standard performance indices]]
   - [[control-theory/42-optimal-control-1#Why multipliers|Why multipliers]]
   - [[control-theory/42-optimal-control-1#The recipe: three equations|The recipe: three equations]]
   - [[control-theory/42-optimal-control-1#The recipe: boundary conditions|The recipe: boundary conditions]]
   - [[control-theory/42-optimal-control-1#A worked problem: the setup|A worked problem: the setup]]
   - [[control-theory/42-optimal-control-1#A worked problem: solving it|A worked problem: solving it]]
   - [[control-theory/42-optimal-control-1#A worked problem: two candidates|A worked problem: two candidates]]
   - [[control-theory/42-optimal-control-1#Checking by brute force|Checking by brute force]]
   - [[control-theory/42-optimal-control-1#Worked example 1: scoring fresh candidate plans|Worked examples]] (6): start at the first and work through all 6
2. **[[mathematics/06-calculus/04-calculus-3/03-optimization|The calculus of extrema and single-stage decisions]]**
   - [[mathematics/06-calculus/04-calculus-3/03-optimization#1. Critical points|1. Critical points]]
   - [[mathematics/06-calculus/04-calculus-3/03-optimization#2. The saddle point|2. The saddle point]]
   - [[mathematics/06-calculus/04-calculus-3/03-optimization#3. The second derivative test|3. The second derivative test]]
   - [[mathematics/06-calculus/04-calculus-3/03-optimization#4. Constrained optimisation and Lagrange multipliers|4. Constrained optimisation and Lagrange multipliers]]
   - [[mathematics/06-calculus/04-calculus-3/03-optimization#5. Practice — problems|5. Practice — problems]]
3. **[[control-theory/43-optimal-control-2|The minimum time, minimum fuel and minimum energy policies]]**
   - [[control-theory/43-optimal-control-2#What minimum-energy control is|What minimum-energy control is]]
   - [[control-theory/43-optimal-control-2#The plant: it runs away on its own|The plant: it runs away on its own]]
   - [[control-theory/43-optimal-control-2#The recipe on this plant|The recipe on this plant]]
   - [[control-theory/43-optimal-control-2#Finding the last unknown|Finding the last unknown]]
   - [[control-theory/43-optimal-control-2#The general formula|The general formula]]
   - [[control-theory/43-optimal-control-2#Deadbeat control|Deadbeat control]]
   - [[control-theory/43-optimal-control-2#Deadbeat against minimum energy|Deadbeat against minimum energy]]
   - [[control-theory/43-optimal-control-2#Speed costs effort|Speed costs effort]]
   - [[control-theory/43-optimal-control-2#Worked example 1: spreading effort on a cart that only adds|Worked examples]] (6): start at the first and work through all 6
4. **[[control-theory/45-optimal-control-4|The variational calculus and continuous optimal control]]**
   - [[control-theory/45-optimal-control-4#What continuous-time optimal control is|What continuous-time optimal control is]]
   - [[control-theory/45-optimal-control-4#The Euler–Lagrange equations|The Euler–Lagrange equations]]
   - [[control-theory/45-optimal-control-4#The worked problem: charging an inductor|The worked problem: charging an inductor]]
   - [[control-theory/45-optimal-control-4#The worked problem: finding c|The worked problem: finding c]]
   - [[control-theory/45-optimal-control-4#Why the voltage rises|Why the voltage rises]]
   - [[control-theory/45-optimal-control-4#A second-order plant: the suspension test|A second-order plant: the suspension test]]
   - [[control-theory/45-optimal-control-4#When you need a computer|When you need a computer]]
   - [[control-theory/45-optimal-control-4#Worked example 1: a leakier plant, pushed later and harder|Worked examples]] (8): start at the first and work through all 8
   - [[control-theory/45-optimal-control-4#Runnable check: solve the suspension test by simulation|Runnable check: solve the suspension test by simulation]]
5. **[[control-theory/46-lqr|Designing linear quadratic regulators]]**
   - [[control-theory/46-lqr#What LQR is|What LQR is]]
   - [[control-theory/46-lqr#The LQR solution|The LQR solution]]
   - [[control-theory/46-lqr#A scalar LQR on the car|A scalar LQR on the car]]
   - [[control-theory/46-lqr#Choosing Q and R|Choosing Q and R]]
   - [[control-theory/46-lqr#The tuning loop|The tuning loop]]
   - [[control-theory/46-lqr#Why it beats pole placement|Why it beats pole placement]]
   - [[control-theory/46-lqr#Worked example 1: an unstable scalar plant|Worked examples]] (8): start at the first and work through all 8
   - [[control-theory/46-lqr#Runnable check: the unstable scalar LQR, simulated|Runnable check: the unstable scalar LQR, simulated]]
6. **[[control-theory/44-optimal-control-3|The maximum principle and Hamilton-Jacobi theory]]**
   - [[control-theory/44-optimal-control-3#What the Riccati equation does|What the Riccati equation does]]
   - [[control-theory/44-optimal-control-3#The sweep: guess the costate|The sweep: guess the costate]]
   - [[control-theory/44-optimal-control-3#The cost-to-go|The cost-to-go]]
   - [[control-theory/44-optimal-control-3#The worked problem: the setup|The worked problem: the setup]]
   - [[control-theory/44-optimal-control-3#The worked problem: the backward sweep|The worked problem: the backward sweep]]
   - [[control-theory/44-optimal-control-3#The worked problem: running it forwards|The worked problem: running it forwards]]
   - [[control-theory/44-optimal-control-3#The steady state, and a surprise|The steady state, and a surprise]]
   - [[control-theory/44-optimal-control-3#Pricing a fixed gain: the Lyapunov equation|Pricing a fixed gain: the Lyapunov equation]]
   - [[control-theory/44-optimal-control-3#Worked example 1: one Riccati step on a stable plant|Worked examples]] (8): start at the first and work through all 8
7. **[[control-theory/41-kalman-filter|State estimation and linear filters]]**
   - [[control-theory/41-kalman-filter#What the Kalman filter is|What the Kalman filter is]]
   - [[control-theory/41-kalman-filter#One update by hand|One update by hand]]
   - [[control-theory/41-kalman-filter#The discrete algorithm|The discrete algorithm]]
   - [[control-theory/41-kalman-filter#The gain is a trust ratio|The gain is a trust ratio]]
   - [[control-theory/41-kalman-filter#The filter on the car|The filter on the car]]
   - [[control-theory/41-kalman-filter#Tuning it|Tuning it]]
   - [[control-theory/41-kalman-filter#Checking it with the innovation|Checking it with the innovation]]
   - [[control-theory/41-kalman-filter#Nonlinear versions|Nonlinear versions]]
   - [[control-theory/41-kalman-filter#Sensor fusion|Sensor fusion]]
   - [[control-theory/41-kalman-filter#Practical notes|Practical notes]]
   - [[control-theory/41-kalman-filter#Worked example 1: one full predict and update cycle|Worked examples]] (6): start at the first and work through all 6
8. **[[control-theory/47-lqg-and-mpc|Applied optimum control examples]]**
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

## About this page

The details come from the University of Lagos Department of Systems Engineering student handbook for the B.Eng. Systems Engineering programme (2024–2026), which follows the CCMAS curriculum. Where one line of the course content named several topics, they are split or grouped so each line stands alone, and the topics are listed in the order you learn them. A topic whose lesson isn't written yet opens its Coming soon page.

Back to [[unilag-ccmas-systems-engineering/index|all courses]].
