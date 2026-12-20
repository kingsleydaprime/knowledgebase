---
id: 7c888073-c964-4c17-8de3-1592811fe671
kind: guide
---

# SSG 522: Systems Analysis and Dynamics

**This page is the contents of SSG 522: every topic in the course outline, the lessons that teach it, and every part of each lesson you read.**

- **Level:** 500 Level, second semester
- **Units:** 2
- **Status:** Compulsory

## Topics

Read the topics in order. Under each topic is every part you read, in the order the lessons teach it, and each one links straight to it. Where a line says *worked examples*, start at the first one and work through them all.

1. **[[systems-engineering/02-the-postulates-of-systems-analysis|The fundamental postulates of systems analysis]]**
2. **[[digital-signal-processing/01-signals-and-systems|Signals]]**
   - [[digital-signal-processing/01-signals-and-systems#What a signal is, precisely|What a signal is]]
   - [[digital-signal-processing/01-signals-and-systems#The building-block signals|The building-block signals]]
   - [[digital-signal-processing/01-signals-and-systems#What a system does|What a system does]]
   - [[digital-signal-processing/01-signals-and-systems#LTI — the abstraction that makes DSP tractable|Linear time-invariant systems]]
   - [[digital-signal-processing/01-signals-and-systems#Why DSP is everywhere|Why DSP is everywhere]]
   - [[digital-signal-processing/01-signals-and-systems#Key insight|Key insight]]
3. **[[information-theory/01-what-information-is|Information]]**
   - [[information-theory/01-what-information-is#Self-information|Self-information]]
   - [[information-theory/01-what-information-is#Entropy|Entropy]]
   - [[information-theory/01-what-information-is#The binary entropy function|The binary entropy function]]
   - [[information-theory/01-what-information-is#Why "entropy"|Why "entropy"]]
   - [[information-theory/01-what-information-is#What entropy is not|What entropy is not]]
   - [[information-theory/01-what-information-is#Where this goes|Where this goes]]
4. **[[control-theory/01-what-control-theory-is-1|Feedback]]**
   - [[control-theory/01-what-control-theory-is-1#Closed loop: measure, compare, correct|Open loop and closed loop]]
   - [[control-theory/01-what-control-theory-is-1#The cruise control on a hill: the setup|The cruise control on a hill: the setup]]
   - [[control-theory/01-what-control-theory-is-1#The cruise control on a hill: what happens|The cruise control on a hill: what happens]]
   - [[control-theory/01-what-control-theory-is-1#What feedback buys you: disturbances and a wrong model|What feedback buys you]]
   - [[control-theory/01-what-control-theory-is-1#What feedback buys you: unstable plants and faster ones|What feedback buys you: unstable plants and faster ones]]
   - [[control-theory/01-what-control-theory-is-1#Worked example 1: a boat, open loop against closed loop on a current|Worked examples]] (6): start at the first and work through all 6
   - [[control-theory/02-what-control-theory-is-2#What feedback costs|What feedback costs]]
   - [[control-theory/02-what-control-theory-is-2#Feedforward: acting before the error|Feedforward]]
   - [[control-theory/02-what-control-theory-is-2#Feedforward on the car|Feedforward on the car]]
   - [[control-theory/02-what-control-theory-is-2#The six requirements|The six requirements]]
   - [[control-theory/02-what-control-theory-is-2#One input or many|One input or many]]
   - [[control-theory/02-what-control-theory-is-2#The two traditions|The two traditions]]
   - [[control-theory/02-what-control-theory-is-2#Where control shows up|Where control shows up]]
   - [[control-theory/02-what-control-theory-is-2#Worked example 1: feedforward does the bulk, feedback the rest|Worked examples]] (6): start at the first and work through all 6
5. **[[control-theory/03-modelling-1|Dynamic system variables]]**
   - [[control-theory/03-modelling-1#What a model is|What a model is]]
   - [[control-theory/03-modelling-1#The same equation in different clothes|The same equation in different clothes]]
   - [[control-theory/03-modelling-1#Why Laplace|Why Laplace]]
   - [[control-theory/03-modelling-1#The transforms worth knowing|The transforms worth knowing]]
   - [[control-theory/03-modelling-1#The transfer function of the car|The transfer function]]
   - [[control-theory/03-modelling-1#What poles mean|What poles mean]]
   - [[control-theory/03-modelling-1#The five kinds of pole|The five kinds of pole]]
   - [[control-theory/03-modelling-1#Poles: the stability rule|Poles and stability]]
   - [[control-theory/03-modelling-1#What zeros mean|What zeros mean]]
   - [[control-theory/03-modelling-1#Right-half-plane zeros in real life|Right-half-plane zeros in real life]]
   - [[control-theory/03-modelling-1#Worked example 1: a tank, from balance to poles|Worked examples]] (4): start at the first and work through all 4
   - [[control-theory/04-modelling-2#The RLC circuit|Electrical models]]
   - [[control-theory/04-modelling-2#Mesh analysis: two loops|Mesh analysis: two loops]]
   - [[control-theory/04-modelling-2#Mesh analysis: Cramer's rule|Mesh analysis: Cramer's rule]]
   - [[control-theory/04-modelling-2#Op-amps|Op-amps]]
   - [[control-theory/04-modelling-2#Loading: why stages don't just multiply|Loading: why stages don't just multiply]]
   - [[control-theory/04-modelling-2#Worked example 1: output across the resistor — a high-pass in disguise|Worked examples]] (8): start at the first and work through all 8
   - [[control-theory/05-modelling-3#The three elements|Mechanical models]]
   - [[control-theory/05-modelling-3#Springs together|Springs together]]
   - [[control-theory/05-modelling-3#The method: one equation per displacement|The method: one equation per displacement]]
   - [[control-theory/05-modelling-3#A two-mass system|A two-mass system]]
   - [[control-theory/05-modelling-3#The two-mass system with numbers|The two-mass system with numbers]]
   - [[control-theory/05-modelling-3#The force-voltage analogy|The force-voltage analogy]]
   - [[control-theory/05-modelling-3#From the equations to state space|From the equations to state space]]
   - [[control-theory/05-modelling-3#Worked example 1: one mass, spring and damper, with numbers|Worked examples]] (6): start at the first and work through all 6
   - [[control-theory/06-modelling-4#The DC motor's equations|Rotational models and the DC motor]]
   - [[control-theory/06-modelling-4#The motor's constants from its curve|The motor's constants from its curve]]
   - [[control-theory/06-modelling-4#Putting it together|Putting it together]]
   - [[control-theory/06-modelling-4#The geared motor as a block diagram|The geared motor as a block diagram]]
   - [[control-theory/06-modelling-4#Worked example 1: a two-inertia system whose angle never settles|Worked examples]] (8): start at the first and work through all 8
   - [[control-theory/07-modelling-5#Linearisation|Linearisation]]
   - [[control-theory/07-modelling-5#Linearisation in general|Linearisation in general]]
   - [[control-theory/07-modelling-5#Linearisation: the pendulum and the limits|Linearisation: the pendulum and the limits]]
   - [[control-theory/07-modelling-5#System identification|System identification]]
   - [[control-theory/07-modelling-5#Identification: the traps|Identification: the traps]]
   - [[control-theory/07-modelling-5#Standard forms|Standard forms]]
   - [[control-theory/07-modelling-5#Worked example 1: linearising drag at a different operating point|Worked examples]] (6): start at the first and work through all 6
6. **[[mechatronics/13-mechanical-system-elements|Relationships between a model's variables]]**
   - [[mechatronics/13-mechanical-system-elements#The mass, M|The mass]]
   - [[mechatronics/13-mechanical-system-elements#Worked example 1: from weight to mass to force|Worked example 1: from weight to mass to force]]
   - [[mechatronics/13-mechanical-system-elements#The spring, K|The spring]]
   - [[mechatronics/13-mechanical-system-elements#Worked example 2: a spring whose far end is ahead (the sign slip case)|Worked example 2: a spring whose far end is ahead (the sign slip case)]]
   - [[mechatronics/13-mechanical-system-elements#The damper, f|The damper]]
   - [[mechatronics/13-mechanical-system-elements#Worked example 3: damper ends moving opposite ways|Worked example 3: damper ends moving opposite ways]]
   - [[mechatronics/13-mechanical-system-elements#Here are the three rotational elements|Rotational elements]]
   - [[mechatronics/13-mechanical-system-elements#The inertia, J, and the torsional spring, K|The inertia, J, and the torsional spring, K]]
   - [[mechatronics/13-mechanical-system-elements#The rotational damper, f|The rotational damper, f]]
   - [[mechatronics/13-mechanical-system-elements#Worked example 4: torque from angular acceleration|Worked example 4: torque from angular acceleration]]
   - [[mechatronics/13-mechanical-system-elements#The D operator: a shorthand|The D operator]]
   - [[mechatronics/13-mechanical-system-elements#Worked example 5: a whole equation in D form|Worked example 5: a whole equation in D form]]
   - [[mechatronics/13-mechanical-system-elements#Limits: ideal elements, honest ranges|Limits: ideal elements, honest ranges]]
7. **[[mechatronics/14-translational-systems|Writing the equations of a dynamic model network]]**
   - [[mechatronics/14-translational-systems#Step 1: the free-body diagram|The free-body diagram]]
   - [[mechatronics/14-translational-systems#Step 2: the equation of motion|Step 2: the equation of motion]]
   - [[mechatronics/14-translational-systems#Worked example 1: the equation of motion, with numbers in|Worked example 1: the equation of motion, with numbers in]]
   - [[mechatronics/14-translational-systems#Step 3: the mechanical network|The mechanical network]]
   - [[mechatronics/14-translational-systems#Reading equations off a network|Reading equations off a network]]
   - [[mechatronics/14-translational-systems#Worked example 2: two nodes, writing both equations|Worked example 2: two nodes, writing both equations]]
   - [[mechatronics/14-translational-systems#A three-mass system|A three-mass system]]
   - [[mechatronics/14-translational-systems#The three-mass network|The three-mass network]]
   - [[mechatronics/14-translational-systems#The three-mass equations|A three-mass system]]
   - [[mechatronics/14-translational-systems#Checking the equations|Checking the equations]]
   - [[mechatronics/14-translational-systems#Worked example 3: the massless node, fresh topology|Worked example 3: the massless node, fresh topology]]
   - [[mechatronics/14-translational-systems#Limits: what the network quietly assumes|Limits: what the network quietly assumes]]
8. **[[control-theory/09-block-diagrams-1|Representing a system model]]**
   - [[control-theory/09-block-diagrams-1#The elements of a block diagram|Block diagram elements]]
   - [[control-theory/09-block-diagrams-1#Series and parallel|Series and parallel]]
   - [[control-theory/09-block-diagrams-1#The feedback rule|Series, parallel and feedback]]
   - [[control-theory/09-block-diagrams-1#The loop gain and the characteristic equation|The loop gain and the characteristic equation]]
   - [[control-theory/09-block-diagrams-1#The cruise control as a loop|The cruise control as a loop]]
   - [[control-theory/09-block-diagrams-1#Worked example 1: series multiplies, parallel adds — with a subtraction|Worked examples]] (6): start at the first and work through all 6
   - [[control-theory/10-block-diagrams-2#The reduction procedure|Block diagram reduction]]
   - [[control-theory/10-block-diagrams-2#Worked: nested loops|Worked: nested loops]]
   - [[control-theory/10-block-diagrams-2#Nested loops: working from the inside out|Nested loops: working from the inside out]]
   - [[control-theory/10-block-diagrams-2#Worked: overlapping loops|Worked: overlapping loops]]
   - [[control-theory/10-block-diagrams-2#Overlapping loops: making the move|Overlapping loops: making the move]]
   - [[control-theory/10-block-diagrams-2#Worked example 1: nested loops, fresh numbers|Worked examples]] (6): start at the first and work through all 6
   - [[control-theory/11-block-diagrams-3#Superposition: the procedure|Disturbances and superposition]]
   - [[control-theory/11-block-diagrams-3#The general disturbance loop|The general disturbance loop]]
   - [[control-theory/11-block-diagrams-3#Worked: a disturbance on a motor|Worked: a disturbance on a motor]]
   - [[control-theory/11-block-diagrams-3#How much the disturbance moves the output|How much the disturbance moves the output]]
   - [[control-theory/11-block-diagrams-3#Many inputs, many outputs|Many inputs, many outputs]]
   - [[control-theory/11-block-diagrams-3#Worked example 1: the general loop with numbers, and a negative disturbance|Worked examples]] (6): start at the first and work through all 6
9. **[[control-theory/14-time-response-1|Solving system equations analytically]]**
   - [[control-theory/14-time-response-1#First-order systems|First-order systems]]
   - [[control-theory/14-time-response-1#The car's first-order response|The car's first-order response]]
   - [[control-theory/14-time-response-1#Worked example 1: a first-order step, with fresh numbers|Worked examples]] (2): start at the first and work through all 2
   - [[control-theory/14-time-response-1#Forced and natural response|Forced and natural response]]
   - [[control-theory/14-time-response-1#Worked example 2: forced and natural parts, split by hand|Worked examples]] (2): start at the first and work through all 2
   - [[control-theory/14-time-response-1#Reading a first-order step response|Reading a first-order step response]]
   - [[control-theory/14-time-response-1#Worked example 3: reading a model off a first-order plot|Worked examples]] (2): start at the first and work through all 2
   - [[control-theory/14-time-response-1#Second-order systems: the two numbers|Second-order systems]]
   - [[control-theory/14-time-response-1#Second-order systems: the four shapes|Second-order systems: the four shapes]]
   - [[control-theory/14-time-response-1#Reading the poles|Reading the poles]]
   - [[control-theory/14-time-response-1#What each distance means|What each distance means]]
   - [[control-theory/14-time-response-1#Step response specifications|Step response specifications]]
   - [[control-theory/14-time-response-1#The suspension, worked|The suspension, worked]]
   - [[control-theory/14-time-response-1#Two results that shape design|Two results that shape design]]
   - [[control-theory/14-time-response-1#Worked example 4: second-order specifications, worked|Worked examples]] (4): start at the first and work through all 4
   - [[control-theory/14-time-response-1#Limits: two formulas, honestly labelled|Limits: two formulas, honestly labelled]]
   - [[control-theory/15-time-response-2#Dominant poles|Dominant poles]]
   - [[control-theory/15-time-response-2#Dominant poles: an example|Dominant poles worked examples]] (3): start at the first and work through all 3
   - [[control-theory/15-time-response-2#Time delay|Time delay]]
   - [[control-theory/15-time-response-2#Worked example 2: the Padé zero of a delay|Worked examples]] (2): start at the first and work through all 2
   - [[control-theory/15-time-response-2#Where delay comes from|Where delay comes from]]
   - [[control-theory/15-time-response-2#Reading a real step test|Reading a real step test]]
   - [[control-theory/15-time-response-2#Reading the step test: the numbers|Reading the step test: the numbers]]
   - [[control-theory/15-time-response-2#Worked example 3: a step test, read off with fresh numbers|Worked examples]] (2): start at the first and work through all 2
   - [[control-theory/15-time-response-2#Runnable check: simulate that step test|Runnable check: simulate that step test]]
   - [[control-theory/15-time-response-2#Worked example 4: zeta and omega_n from an oscillating trace|Worked examples]] (2): start at the first and work through all 2
   - [[control-theory/15-time-response-2#Limits: approximations with addresses|Limits: approximations with addresses]]
10. **[[control-theory/14-time-response-1|Free response of linear systems]]**
   - [[control-theory/14-time-response-1#First-order systems|First-order systems]]
   - [[control-theory/14-time-response-1#The car's first-order response|The car's first-order response]]
   - [[control-theory/14-time-response-1#Worked example 1: a first-order step, with fresh numbers|Worked examples]] (2): start at the first and work through all 2
   - [[control-theory/14-time-response-1#Forced and natural response|Forced and natural response]]
   - [[control-theory/14-time-response-1#Worked example 2: forced and natural parts, split by hand|Worked examples]] (2): start at the first and work through all 2
   - [[control-theory/14-time-response-1#Reading a first-order step response|Reading a first-order step response]]
   - [[control-theory/14-time-response-1#Worked example 3: reading a model off a first-order plot|Worked examples]] (2): start at the first and work through all 2
   - [[control-theory/14-time-response-1#Second-order systems: the two numbers|Second-order systems]]
   - [[control-theory/14-time-response-1#Second-order systems: the four shapes|Second-order systems: the four shapes]]
   - [[control-theory/14-time-response-1#Reading the poles|Reading the poles]]
   - [[control-theory/14-time-response-1#What each distance means|What each distance means]]
   - [[control-theory/14-time-response-1#Step response specifications|Step response specifications]]
   - [[control-theory/14-time-response-1#The suspension, worked|The suspension, worked]]
   - [[control-theory/14-time-response-1#Two results that shape design|Two results that shape design]]
   - [[control-theory/14-time-response-1#Worked example 4: second-order specifications, worked|Worked examples]] (4): start at the first and work through all 4
   - [[control-theory/14-time-response-1#Limits: two formulas, honestly labelled|Limits: two formulas, honestly labelled]]
   - [[control-theory/15-time-response-2#Dominant poles|Dominant poles]]
   - [[control-theory/15-time-response-2#Dominant poles: an example|Dominant poles worked examples]] (3): start at the first and work through all 3
   - [[control-theory/15-time-response-2#Time delay|Time delay]]
   - [[control-theory/15-time-response-2#Worked example 2: the Padé zero of a delay|Worked examples]] (2): start at the first and work through all 2
   - [[control-theory/15-time-response-2#Where delay comes from|Where delay comes from]]
   - [[control-theory/15-time-response-2#Reading a real step test|Reading a real step test]]
   - [[control-theory/15-time-response-2#Reading the step test: the numbers|Reading the step test: the numbers]]
   - [[control-theory/15-time-response-2#Worked example 3: a step test, read off with fresh numbers|Worked examples]] (2): start at the first and work through all 2
   - [[control-theory/15-time-response-2#Runnable check: simulate that step test|Runnable check: simulate that step test]]
   - [[control-theory/15-time-response-2#Worked example 4: zeta and omega_n from an oscillating trace|Worked examples]] (2): start at the first and work through all 2
   - [[control-theory/15-time-response-2#Limits: approximations with addresses|Limits: approximations with addresses]]
11. **[[control-theory/14-time-response-1|Forced response of linear systems]]**
   - [[control-theory/14-time-response-1#First-order systems|First-order systems]]
   - [[control-theory/14-time-response-1#The car's first-order response|The car's first-order response]]
   - [[control-theory/14-time-response-1#Worked example 1: a first-order step, with fresh numbers|Worked examples]] (2): start at the first and work through all 2
   - [[control-theory/14-time-response-1#Forced and natural response|Forced and natural response]]
   - [[control-theory/14-time-response-1#Worked example 2: forced and natural parts, split by hand|Worked examples]] (2): start at the first and work through all 2
   - [[control-theory/14-time-response-1#Reading a first-order step response|Reading a first-order step response]]
   - [[control-theory/14-time-response-1#Worked example 3: reading a model off a first-order plot|Worked examples]] (2): start at the first and work through all 2
   - [[control-theory/14-time-response-1#Second-order systems: the two numbers|Second-order systems]]
   - [[control-theory/14-time-response-1#Second-order systems: the four shapes|Second-order systems: the four shapes]]
   - [[control-theory/14-time-response-1#Reading the poles|Reading the poles]]
   - [[control-theory/14-time-response-1#What each distance means|What each distance means]]
   - [[control-theory/14-time-response-1#Step response specifications|Step response specifications]]
   - [[control-theory/14-time-response-1#The suspension, worked|The suspension, worked]]
   - [[control-theory/14-time-response-1#Two results that shape design|Two results that shape design]]
   - [[control-theory/14-time-response-1#Worked example 4: second-order specifications, worked|Worked examples]] (4): start at the first and work through all 4
   - [[control-theory/14-time-response-1#Limits: two formulas, honestly labelled|Limits: two formulas, honestly labelled]]
   - [[control-theory/15-time-response-2#Dominant poles|Dominant poles]]
   - [[control-theory/15-time-response-2#Dominant poles: an example|Dominant poles worked examples]] (3): start at the first and work through all 3
   - [[control-theory/15-time-response-2#Time delay|Time delay]]
   - [[control-theory/15-time-response-2#Worked example 2: the Padé zero of a delay|Worked examples]] (2): start at the first and work through all 2
   - [[control-theory/15-time-response-2#Where delay comes from|Where delay comes from]]
   - [[control-theory/15-time-response-2#Reading a real step test|Reading a real step test]]
   - [[control-theory/15-time-response-2#Reading the step test: the numbers|Reading the step test: the numbers]]
   - [[control-theory/15-time-response-2#Worked example 3: a step test, read off with fresh numbers|Worked examples]] (2): start at the first and work through all 2
   - [[control-theory/15-time-response-2#Runnable check: simulate that step test|Runnable check: simulate that step test]]
   - [[control-theory/15-time-response-2#Worked example 4: zeta and omega_n from an oscillating trace|Worked examples]] (2): start at the first and work through all 2
   - [[control-theory/15-time-response-2#Limits: approximations with addresses|Limits: approximations with addresses]]
12. **[[control-theory/20-sensitivity-to-parameter-changes|Parameter variation and system changes]]**
   - [[control-theory/20-sensitivity-to-parameter-changes#What sensitivity to parameter changes is|What sensitivity to parameter changes is]]
   - [[control-theory/20-sensitivity-to-parameter-changes#The two functions, derived|The two functions, derived]]
   - [[control-theory/20-sensitivity-to-parameter-changes#Worked example 1: S and T at several frequencies|Worked examples]] (10): start at the first and work through all 10
   - [[control-theory/20-sensitivity-to-parameter-changes#Runnable check: S and T from the formula|Runnable check: S and T from the formula]]

## About this page

The details come from the old UNILAG B.Sc. Systems Engineering curriculum. Where one line of the outline named several topics, each one is listed on its own. The topics are listed in the order you learn them, which is not always the order of the official outline. A topic whose lesson isn't written yet opens its Coming soon page. A topic marked *coming soon* gets its parts listed once its lesson is written. *(Asked in past papers)* is only shown where a question bank has a question on it.

Back to [[old-unilag-systems-engineering/index|all courses]].
