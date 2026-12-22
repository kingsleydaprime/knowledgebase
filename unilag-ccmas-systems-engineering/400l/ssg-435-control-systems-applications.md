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

1. **[[control-theory/70-optimal-control-1|Optimum systems control problems in engineering]]**
   - [[control-theory/70-optimal-control-1#What optimal control is|What optimal control is]]
   - [[control-theory/70-optimal-control-1#The standard performance indices|The standard performance indices]]
   - [[control-theory/70-optimal-control-1#Why multipliers|Why multipliers]]
   - [[control-theory/70-optimal-control-1#The recipe: three equations|The recipe: three equations]]
   - [[control-theory/70-optimal-control-1#The recipe: boundary conditions|The recipe: boundary conditions]]
   - [[control-theory/70-optimal-control-1#A worked problem: the setup|A worked problem: the setup]]
   - [[control-theory/70-optimal-control-1#A worked problem: solving it|A worked problem: solving it]]
   - [[control-theory/70-optimal-control-1#A worked problem: two candidates|A worked problem: two candidates]]
   - [[control-theory/70-optimal-control-1#Checking by brute force|Checking by brute force]]
2. **[[mathematics/06-calculus/04-calculus-3/03-optimization|The calculus of extrema and single-stage decisions]]**
   - [[mathematics/06-calculus/04-calculus-3/03-optimization#What multivariable optimisation is|What multivariable optimisation is]]
   - [[mathematics/06-calculus/04-calculus-3/03-optimization#1. Critical points|1. Critical points]]
   - [[mathematics/06-calculus/04-calculus-3/03-optimization#2. The saddle point|2. The saddle point]]
   - [[mathematics/06-calculus/04-calculus-3/03-optimization#3. The second derivative test|3. The second derivative test]]
   - [[mathematics/06-calculus/04-calculus-3/03-optimization#4. Constrained optimisation and Lagrange multipliers|4. Constrained optimisation and Lagrange multipliers]]
   - [[mathematics/06-calculus/04-calculus-3/03-optimization#5. Practice — problems|5. Practice — problems]]
3. **[[control-theory/72-optimal-control-3|The minimum time, minimum fuel and minimum energy policies]]**
   - [[control-theory/72-optimal-control-3#What minimum-energy control is|What minimum-energy control is]]
   - [[control-theory/72-optimal-control-3#The plant: it runs away on its own|The plant: it runs away on its own]]
   - [[control-theory/72-optimal-control-3#The recipe on this plant|The recipe on this plant]]
   - [[control-theory/72-optimal-control-3#Finding the last unknown|Finding the last unknown]]
   - [[control-theory/72-optimal-control-3#The general formula|The general formula]]
   - [[control-theory/72-optimal-control-3#Deadbeat control|Deadbeat control]]
   - [[control-theory/72-optimal-control-3#Deadbeat against minimum energy|Deadbeat against minimum energy]]
   - [[control-theory/72-optimal-control-3#Speed costs effort|Speed costs effort]]
4. **[[control-theory/76-optimal-control-7|The variational calculus and continuous optimal control]]**
   - [[control-theory/76-optimal-control-7#What continuous-time optimal control is|What continuous-time optimal control is]]
   - [[control-theory/76-optimal-control-7#The Euler–Lagrange equations|The Euler–Lagrange equations]]
   - [[control-theory/76-optimal-control-7#The worked problem: charging an inductor|The worked problem: charging an inductor]]
   - [[control-theory/76-optimal-control-7#The worked problem: finding c|The worked problem: finding c]]
   - [[control-theory/76-optimal-control-7#Why the voltage rises|Why the voltage rises]]
   - [[control-theory/76-optimal-control-7#A second-order plant: the suspension test|A second-order plant: the suspension test]]
   - [[control-theory/76-optimal-control-7#When you need a computer|When you need a computer]]
5. **[[control-theory/78-lqr-1|Designing linear quadratic regulators]]**
   - [[control-theory/78-lqr-1#What LQR is|What LQR is]]
   - [[control-theory/78-lqr-1#The LQR solution|The LQR solution]]
   - [[control-theory/78-lqr-1#A scalar LQR on the car|A scalar LQR on the car]]
   - [[control-theory/78-lqr-1#Choosing Q and R|Choosing Q and R]]
   - [[control-theory/78-lqr-1#The tuning loop|The tuning loop]]
   - [[control-theory/78-lqr-1#Why it beats pole placement|Why it beats pole placement]]
6. **[[control-theory/74-optimal-control-5|The maximum principle and Hamilton-Jacobi theory]]**
   - [[control-theory/74-optimal-control-5#What the Riccati equation does|What the Riccati equation does]]
   - [[control-theory/74-optimal-control-5#The sweep: guess the costate|The sweep: guess the costate]]
   - [[control-theory/74-optimal-control-5#The cost-to-go|The cost-to-go]]
   - [[control-theory/74-optimal-control-5#The worked problem: the setup|The worked problem: the setup]]
   - [[control-theory/74-optimal-control-5#The worked problem: the backward sweep|The worked problem: the backward sweep]]
   - [[control-theory/74-optimal-control-5#The worked problem: running it forwards|The worked problem: running it forwards]]
   - [[control-theory/74-optimal-control-5#The steady state, and a surprise|The steady state, and a surprise]]
   - [[control-theory/74-optimal-control-5#Pricing a fixed gain: the Lyapunov equation|Pricing a fixed gain: the Lyapunov equation]]
7. **[[control-theory/68-kalman-filter-1|State estimation and linear filters]]**
   - [[control-theory/68-kalman-filter-1#What the Kalman filter is|What the Kalman filter is]]
   - [[control-theory/68-kalman-filter-1#One update by hand|One update by hand]]
   - [[control-theory/68-kalman-filter-1#The discrete algorithm|The discrete algorithm]]
   - [[control-theory/68-kalman-filter-1#The gain is a trust ratio|The gain is a trust ratio]]
   - [[control-theory/68-kalman-filter-1#The filter on the car|The filter on the car]]
   - [[control-theory/68-kalman-filter-1#Tuning it|Tuning it]]
   - [[control-theory/68-kalman-filter-1#Checking it with the innovation|Checking it with the innovation]]
   - [[control-theory/68-kalman-filter-1#Nonlinear versions|Nonlinear versions]]
   - [[control-theory/68-kalman-filter-1#Sensor fusion|Sensor fusion]]
   - [[control-theory/68-kalman-filter-1#Practical notes|Practical notes]]
8. **[[control-theory/80-lqg-and-mpc-1|Applied optimum control examples]]**
   - [[control-theory/80-lqg-and-mpc-1#What LQG and MPC are|What LQG and MPC are]]
   - [[control-theory/80-lqg-and-mpc-1#LQG and the loss of margins|LQG and the loss of margins]]
   - [[control-theory/80-lqg-and-mpc-1#What to do about LQG|What to do about LQG]]
   - [[control-theory/80-lqg-and-mpc-1#LQR variants|LQR variants]]
   - [[control-theory/80-lqg-and-mpc-1#Model predictive control|Model predictive control]]
   - [[control-theory/80-lqg-and-mpc-1#Constraints are the whole point|Constraints are the whole point]]
   - [[control-theory/80-lqg-and-mpc-1#What MPC costs|What MPC costs]]
   - [[control-theory/80-lqg-and-mpc-1#Practical guidance|Practical guidance]]

## About this page

The details come from the University of Lagos Department of Systems Engineering student handbook for the B.Eng. Systems Engineering programme (2024–2026), which follows the CCMAS curriculum. Where one line of the course content named several topics, they are split or grouped so each line stands alone, and the topics are listed in the order you learn them. A topic whose lesson isn't written yet opens its Coming soon page.

Back to [[unilag-ccmas-systems-engineering/index|all courses]].
