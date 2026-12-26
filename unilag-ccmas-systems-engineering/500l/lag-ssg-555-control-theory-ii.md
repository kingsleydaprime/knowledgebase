---
id: baa2ad11-efec-4fe9-9bac-0085b0d67207
kind: guide
---

# LAG-SSG 555: Control Theory II

**This page is the contents of LAG-SSG 555: every topic in the course content, the lessons that teach it, and every part of each lesson you read.**

- **Level:** 500 Level, first semester
- **Units:** 2
- **Status:** Elective
- **Option:** Option 4: Electronics and Control Systems

## Topics

Read the topics in order. Under each topic is every part you read, in the order the lessons teach it, and each one links straight to it. Where a line says *worked examples*, start at the first one and work through them all.

1. **[[systems-engineering/01-what-systems-engineering-is|Fundamental concepts and dynamic system variables]]**
   - [[systems-engineering/01-what-systems-engineering-is#What systems engineering is|What systems engineering is]]
   - [[systems-engineering/01-what-systems-engineering-is#The problem it exists to solve|The problem it exists to solve]]
   - [[systems-engineering/01-what-systems-engineering-is#The three things it actually does|The three things it actually does]]
   - [[systems-engineering/01-what-systems-engineering-is#Emergence — the concept underneath all of it|Emergence — the concept underneath all of it]]
   - [[systems-engineering/01-what-systems-engineering-is#Where the cost is committed|Where the cost is committed]]
   - [[systems-engineering/01-what-systems-engineering-is#Why it isn't just senior software engineering|Why it isn't just senior software engineering]]
   - [[systems-engineering/01-what-systems-engineering-is#Where it shows up in this vault|Where it shows up in this vault]]
   - [[systems-engineering/02-the-postulates-of-systems-analysis#What the postulates are|What the postulates are]]
   - [[systems-engineering/02-the-postulates-of-systems-analysis#The system, its components and its boundary|The system, its components and its boundary]]
   - [[systems-engineering/02-the-postulates-of-systems-analysis#Two things to measure|Two things to measure]]
   - [[systems-engineering/02-the-postulates-of-systems-analysis#Postulate 1: the component postulate|Postulate 1: the component postulate]]
   - [[systems-engineering/02-the-postulates-of-systems-analysis#Worked example 1: test it on the table, use it in the fountain|Worked example 1: test it on the table, use it in the fountain]]
   - [[systems-engineering/02-the-postulates-of-systems-analysis#Postulate 2: the continuity postulate|Postulate 2: the continuity postulate]]
   - [[systems-engineering/02-the-postulates-of-systems-analysis#Worked example 2: where the pipe splits|Worked example 2: where the pipe splits]]
   - [[systems-engineering/02-the-postulates-of-systems-analysis#Postulate 3: the compatibility postulate|Postulate 3: the compatibility postulate]]
   - [[systems-engineering/02-the-postulates-of-systems-analysis#Worked example 3: once around the loop|Worked example 3: once around the loop]]
   - [[systems-engineering/02-the-postulates-of-systems-analysis#The whole method on one page|The whole method on one page]]
   - [[systems-engineering/02-the-postulates-of-systems-analysis#Worked example 4: the whole fountain|Worked example 4: the whole fountain]]
   - [[systems-engineering/02-the-postulates-of-systems-analysis#Your turn: a smaller fountain|Your turn: a smaller fountain]]
   - [[systems-engineering/02-the-postulates-of-systems-analysis#Worked example 5: two spouts side by side|Worked examples]] (2)
   - [[systems-engineering/02-the-postulates-of-systems-analysis#Four assumptions that keep the sums easy|Four assumptions that keep the sums easy]]
   - [[systems-engineering/02-the-postulates-of-systems-analysis#Worked example 7: is this pipe linear?|Worked example 7: is this pipe linear?]]
   - [[systems-engineering/02-the-postulates-of-systems-analysis#Mistakes to avoid|Mistakes to avoid]]
   - [[control-theory/56-state-space-1#What state space is|What state space is]]
   - [[control-theory/56-state-space-1#What "state" really means|What "state" really means]]
   - [[control-theory/56-state-space-1#The suspension in state space|The suspension in state space]]
   - [[control-theory/56-state-space-1#Watching the state move|Watching the state move]]
   - [[control-theory/56-state-space-1#Many coordinate choices, one system|Many coordinate choices, one system]]
   - [[control-theory/56-state-space-1#Why bother|Why bother]]
   - [[control-theory/56-state-space-1#Many inputs and outputs|Many inputs and outputs]]
   - [[control-theory/56-state-space-1#Worked example 1: a fresh mass, spring and damper in matrices|Worked examples]] (6)
   - [[control-theory/56-state-space-1#Runnable check: step the state equation|Runnable check: step the state equation]]
2. **[[systems-engineering/02-the-postulates-of-systems-analysis|The fundamental postulates of systems analysis]]**
   - [[systems-engineering/02-the-postulates-of-systems-analysis#What the postulates are|What the postulates are]]
   - [[systems-engineering/02-the-postulates-of-systems-analysis#The system, its components and its boundary|The system, its components and its boundary]]
   - [[systems-engineering/02-the-postulates-of-systems-analysis#Two things to measure|Two things to measure]]
   - [[systems-engineering/02-the-postulates-of-systems-analysis#Postulate 1: the component postulate|Postulate 1: the component postulate]]
   - [[systems-engineering/02-the-postulates-of-systems-analysis#Worked example 1: test it on the table, use it in the fountain|Worked example 1: test it on the table, use it in the fountain]]
   - [[systems-engineering/02-the-postulates-of-systems-analysis#Postulate 2: the continuity postulate|Postulate 2: the continuity postulate]]
   - [[systems-engineering/02-the-postulates-of-systems-analysis#Worked example 2: where the pipe splits|Worked example 2: where the pipe splits]]
   - [[systems-engineering/02-the-postulates-of-systems-analysis#Postulate 3: the compatibility postulate|Postulate 3: the compatibility postulate]]
   - [[systems-engineering/02-the-postulates-of-systems-analysis#Worked example 3: once around the loop|Worked example 3: once around the loop]]
   - [[systems-engineering/02-the-postulates-of-systems-analysis#The whole method on one page|The whole method on one page]]
   - [[systems-engineering/02-the-postulates-of-systems-analysis#Worked example 4: the whole fountain|Worked example 4: the whole fountain]]
   - [[systems-engineering/02-the-postulates-of-systems-analysis#Your turn: a smaller fountain|Your turn: a smaller fountain]]
   - [[systems-engineering/02-the-postulates-of-systems-analysis#Worked example 5: two spouts side by side|Worked examples]] (2)
   - [[systems-engineering/02-the-postulates-of-systems-analysis#Four assumptions that keep the sums easy|Four assumptions that keep the sums easy]]
   - [[systems-engineering/02-the-postulates-of-systems-analysis#Worked example 7: is this pipe linear?|Worked example 7: is this pipe linear?]]
   - [[systems-engineering/02-the-postulates-of-systems-analysis#Mistakes to avoid|Mistakes to avoid]]
3. **[[information-theory/01-what-information-is|Information, signals and feedback]]**
   - [[information-theory/01-what-information-is#What information is|What information is]]
   - [[information-theory/01-what-information-is#Self-information|Self-information]]
   - [[information-theory/01-what-information-is#Entropy|Entropy]]
   - [[information-theory/01-what-information-is#The binary entropy function|The binary entropy function]]
   - [[information-theory/01-what-information-is#Why "entropy"|Why "entropy"]]
   - [[information-theory/01-what-information-is#What entropy is not|What entropy is not]]
   - [[information-theory/01-what-information-is#Where this goes|Where this goes]]
   - [[digital-signal-processing/01-signals-and-systems#What signals and systems are|What signals and systems are]]
   - [[digital-signal-processing/01-signals-and-systems#What a signal is, precisely|What a signal is, precisely]]
   - [[digital-signal-processing/01-signals-and-systems#The building-block signals|The building-block signals]]
   - [[digital-signal-processing/01-signals-and-systems#What a system does|What a system does]]
   - [[digital-signal-processing/01-signals-and-systems#LTI — the abstraction that makes DSP tractable|LTI — the abstraction that makes DSP tractable]]
   - [[digital-signal-processing/01-signals-and-systems#Why DSP is everywhere|Why DSP is everywhere]]
   - [[digital-signal-processing/01-signals-and-systems#Key insight|Key insight]]
   - [[control-theory/01-what-control-theory-is-1#What control theory is|What control theory is]]
   - [[control-theory/01-what-control-theory-is-1#Open loop: decide, apply, hope|Open loop: decide, apply, hope]]
   - [[control-theory/01-what-control-theory-is-1#Closed loop: measure, compare, correct|Closed loop: measure, compare, correct]]
   - [[control-theory/01-what-control-theory-is-1#The cruise control on a hill: the setup|The cruise control on a hill: the setup]]
   - [[control-theory/01-what-control-theory-is-1#The cruise control on a hill: what happens|The cruise control on a hill: what happens]]
   - [[control-theory/01-what-control-theory-is-1#What feedback buys you: disturbances and a wrong model|What feedback buys you: disturbances and a wrong model]]
   - [[control-theory/01-what-control-theory-is-1#What feedback buys you: unstable plants and faster ones|What feedback buys you: unstable plants and faster ones]]
   - [[control-theory/01-what-control-theory-is-1#Worked example 1: a boat, open loop against closed loop on a current|Worked examples]] (6)
4. **[[control-theory/03-modelling-1|Representing system models and relating their variables]]**
   - [[control-theory/03-modelling-1#What a model is|What a model is]]
   - [[control-theory/03-modelling-1#The same equation in different clothes|The same equation in different clothes]]
   - [[control-theory/03-modelling-1#Why Laplace|Why Laplace]]
   - [[control-theory/03-modelling-1#The transforms worth knowing|The transforms worth knowing]]
   - [[control-theory/03-modelling-1#The transfer function of the car|The transfer function of the car]]
5. **[[mechatronics/14-translational-systems|Formulating equations for dynamic model networks]]**
   - [[mechatronics/14-translational-systems#What we are building|What we are building]]
   - [[mechatronics/14-translational-systems#Two tools: the free-body diagram and the network|Two tools: the free-body diagram and the network]]
   - [[mechatronics/14-translational-systems#The running example|The running example]]
   - [[mechatronics/14-translational-systems#Step 1: the free-body diagram|Step 1: the free-body diagram]]
   - [[mechatronics/14-translational-systems#Step 2: the equation of motion|Step 2: the equation of motion]]
   - [[mechatronics/14-translational-systems#Worked example 1: the equation of motion, with numbers in|Worked example 1: the equation of motion, with numbers in]]
   - [[mechatronics/14-translational-systems#Step 3: the mechanical network|Step 3: the mechanical network]]
   - [[mechatronics/14-translational-systems#Reading equations off a network|Reading equations off a network]]
   - [[mechatronics/14-translational-systems#Worked example 2: two nodes, writing both equations|Worked example 2: two nodes, writing both equations]]
   - [[mechatronics/14-translational-systems#A three-mass system|A three-mass system]]
   - [[mechatronics/14-translational-systems#The three-mass network|The three-mass network]]
   - [[mechatronics/14-translational-systems#The three-mass equations|The three-mass equations]]
   - [[mechatronics/14-translational-systems#Checking the equations|Checking the equations]]
   - [[mechatronics/14-translational-systems#Worked example 3: the massless node, fresh topology|Worked example 3: the massless node, fresh topology]]
   - [[control-theory/16-signal-flow-graphs-1#What a signal flow graph is|What a signal flow graph is]]
   - [[control-theory/16-signal-flow-graphs-1#From equations to a graph|From equations to a graph]]
   - [[control-theory/16-signal-flow-graphs-1#Worked example 1: equations become a graph|Worked examples]] (2)
   - [[control-theory/16-signal-flow-graphs-1#From a block diagram to a graph|From a block diagram to a graph]]
   - [[control-theory/16-signal-flow-graphs-1#Converting the overlapping-loop diagram|Converting the overlapping-loop diagram]]
   - [[control-theory/16-signal-flow-graphs-1#Its paths and loops|Its paths and loops]]
   - [[control-theory/16-signal-flow-graphs-1#Worked example 2: a block diagram becomes a graph|Worked examples]] (4)
6. **[[mathematics/06-calculus/05-ode/05-higher-order-linear-equations|Solving the free and forced response of linear systems]]**
   - [[mathematics/06-calculus/05-ode/05-higher-order-linear-equations#What a higher-order linear equation is|What a higher-order linear equation is]]
   - [[mathematics/06-calculus/05-ode/05-higher-order-linear-equations#A machine that eats functions|A machine that eats functions]]
   - [[mathematics/06-calculus/05-ode/05-higher-order-linear-equations#Worked example 1: feed the machine|Worked example 1: feed the machine]]
   - [[mathematics/06-calculus/05-ode/05-higher-order-linear-equations#Why the machine is called linear|Why the machine is called linear]]
   - [[mathematics/06-calculus/05-ode/05-higher-order-linear-equations#Worked example 2: mix two solutions|Worked example 2: mix two solutions]]
   - [[mathematics/06-calculus/05-ode/05-higher-order-linear-equations#When are two solutions really different?|When are two solutions really different?]]
   - [[mathematics/06-calculus/05-ode/05-higher-order-linear-equations#The Wronskian|The Wronskian]]
   - [[mathematics/06-calculus/05-ode/05-higher-order-linear-equations#Worked example 3: two different solutions|Worked examples]] (3)
   - [[mathematics/06-calculus/05-ode/05-higher-order-linear-equations#The general solution|The general solution]]
   - [[mathematics/06-calculus/05-ode/05-higher-order-linear-equations#Worked example 6: find both constants|Worked example 6: find both constants]]
   - [[mathematics/06-calculus/05-ode/05-higher-order-linear-equations#When somebody pushes from outside|When somebody pushes from outside]]
   - [[mathematics/06-calculus/05-ode/05-higher-order-linear-equations#Worked example 7: a constant push|Worked example 7: a constant push]]
   - [[mathematics/06-calculus/05-ode/05-higher-order-linear-equations#The theory on one page|The theory on one page]]
   - [[mathematics/06-calculus/05-ode/06-constant-coefficients-1#What constant coefficients are|What constant coefficients are]]
   - [[mathematics/06-calculus/05-ode/06-constant-coefficients-1#Why we guess an exponential|Why we guess an exponential]]
   - [[mathematics/06-calculus/05-ode/06-constant-coefficients-1#Three kinds of roots, on one page|Three kinds of roots, on one page]]
   - [[mathematics/06-calculus/05-ode/06-constant-coefficients-1#Worked example 1: two different roots|Worked example 1: two different roots]]
   - [[mathematics/06-calculus/05-ode/06-constant-coefficients-1#Where the extra x comes from|Where the extra x comes from]]
   - [[mathematics/06-calculus/05-ode/06-constant-coefficients-1#Worked example 2: one repeated root|Worked example 2: one repeated root]]
   - [[mathematics/06-calculus/05-ode/06-constant-coefficients-1#Where the cos and sin come from|Where the cos and sin come from]]
   - [[mathematics/06-calculus/05-ode/06-constant-coefficients-1#Worked example 3: complex roots|Worked example 3: complex roots]]
   - [[mathematics/06-calculus/05-ode/06-constant-coefficients-1#Job 2: the guess table|Job 2: the guess table]]
   - [[mathematics/06-calculus/05-ode/06-constant-coefficients-1#Job 2: the steps|Job 2: the steps]]
   - [[mathematics/06-calculus/05-ode/06-constant-coefficients-1#Worked example 4: a straight line on the right|Worked examples]] (5)
   - [[mathematics/06-calculus/05-ode/07-constant-coefficients-2#Two more ways to the same place|Two more ways to the same place]]
   - [[mathematics/06-calculus/05-ode/07-constant-coefficients-2#How fast must the knobs turn?|How fast must the knobs turn?]]
   - [[mathematics/06-calculus/05-ode/07-constant-coefficients-2#Variation of parameters on one page|Variation of parameters on one page]]
   - [[mathematics/06-calculus/05-ode/07-constant-coefficients-2#Worked example 1: a question we can also guess|Worked examples]] (3)
   - [[mathematics/06-calculus/05-ode/07-constant-coefficients-2#The D-operator as algebra|The D-operator as algebra]]
   - [[mathematics/06-calculus/05-ode/07-constant-coefficients-2#The D-operator on one page|The D-operator on one page]]
   - [[mathematics/06-calculus/05-ode/07-constant-coefficients-2#Worked example 4: an exponential in one line|Worked examples]] (4)
   - [[mathematics/06-calculus/05-ode/07-constant-coefficients-2#Which method?|Which method?]]
   - [[mathematics/06-calculus/05-ode/08-applications-of-higher-order-equations#What a second-order model is|What a second-order model is]]
   - [[mathematics/06-calculus/05-ode/08-applications-of-higher-order-equations#The equation of a trolley|The equation of a trolley]]
   - [[mathematics/06-calculus/05-ode/08-applications-of-higher-order-equations#The equation of a circuit|The equation of a circuit]]
   - [[mathematics/06-calculus/05-ode/08-applications-of-higher-order-equations#Free, forced and total response|Free, forced and total response]]
   - [[mathematics/06-calculus/05-ode/08-applications-of-higher-order-equations#Two ways to cut the same answer|Two ways to cut the same answer]]
   - [[mathematics/06-calculus/05-ode/08-applications-of-higher-order-equations#The method on one page|The method on one page]]
   - [[mathematics/06-calculus/05-ode/08-applications-of-higher-order-equations#Worked example 1: pulled and let go|Worked examples]] (6)
   - [[mathematics/06-calculus/05-ode/08-applications-of-higher-order-equations#Read the behaviour from the roots|Read the behaviour from the roots]]

## Whole papers and mock exams

For timed practice, sit a whole paper closed-book, then mark it with the worked answers.

- [[unilag-ccmas-systems-engineering/500l/lag-ssg-555-mock-exam-1|Mock Exam 1: a filter with no label, a cold night for an incubator, and a lorry with a trailer]]
- [[unilag-ccmas-systems-engineering/500l/lag-ssg-555-mock-exam-2|Mock Exam 2: a battery with a long wire, one wheel of a bus, and a canoe on the lagoon]]
- [[unilag-ccmas-systems-engineering/500l/lag-ssg-555-mock-exam-3|Mock Exam 3: a door pulled through a damper, a drone that holds its height, and a shower that answers late]]

## About this page

The details come from the University of Lagos Department of Systems Engineering student handbook for the B.Eng. Systems Engineering programme (2024–2026), which follows the CCMAS curriculum. Where one line of the course content named several topics, they are split or grouped so each line stands alone, and the topics are listed in the order you learn them. A topic whose lesson isn't written yet opens its Coming soon page.

Back to [[unilag-ccmas-systems-engineering/index|all courses]].
