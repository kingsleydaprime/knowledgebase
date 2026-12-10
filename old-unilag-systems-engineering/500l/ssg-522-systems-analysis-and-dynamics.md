---
id: 7c888073-c964-4c17-8de3-1592811fe671
kind: guide
---

# SSG 522: Systems Analysis and Dynamics

**This page lists every topic in SSG 522's course outline, and each topic links to the lesson that teaches it.**

Below the list, each topic has its own section: the sub-topics it is made of, each linked straight to the part of the lesson that teaches it, and the past exam questions on it with worked answers.

- **Level:** 500 Level, second semester
- **Units:** 2
- **Status:** Compulsory

## Topics

1. [[systems-engineering/02-the-postulates-of-systems-analysis|The fundamental postulates of systems analysis]]
2. [[digital-signal-processing/01-signals-and-systems|Signals]]
3. [[information-theory/01-what-information-is|Information]]
4. [[control-theory/01-what-control-theory-is-1|Feedback]]
5. [[control-theory/03-modelling-1|Dynamic system variables]]
6. [[mechatronics/13-mechanical-system-elements|Relationships between a model's variables]]
7. [[mechatronics/14-translational-systems|Writing the equations of a dynamic model network]]
8. [[control-theory/09-block-diagrams-1|Representing a system model]]
9. [[control-theory/14-time-response-1|Solving system equations analytically]]
10. [[control-theory/14-time-response-1|Free response of linear systems]]
11. [[control-theory/14-time-response-1|Forced response of linear systems]]
12. [[control-theory/20-sensitivity-to-parameter-changes|Parameter variation and system changes]]

## Signals

What this topic is made of, in the order the lessons teach it. *(Asked in past papers)* marks the parts the question bank has questions on.

- **[[digital-signal-processing/01-signals-and-systems#What a signal is, precisely|What a signal is]]**: A signal is a quantity that changes over time, such as a voltage or a sound.
- **[[digital-signal-processing/01-signals-and-systems#The building-block signals|The building-block signals]]**: Impulses, steps, sinusoids and exponentials, from which other signals are built.
- **[[digital-signal-processing/01-signals-and-systems#LTI — the abstraction that makes DSP tractable|Linear time-invariant systems]]**: An LTI system responds to a sum of inputs with the sum of its responses, the same way at any time.

## Information

What this topic is made of, in the order the lessons teach it. *(Asked in past papers)* marks the parts the question bank has questions on.

- **[[information-theory/01-what-information-is#Self-information|Self-information]]**: The information in one outcome is how surprising it is: rarer outcomes carry more bits.
- **[[information-theory/01-what-information-is#Entropy|Entropy]]**: Entropy is the average information in a random variable's outcome.
- **[[information-theory/01-what-information-is#The binary entropy function|The binary entropy function]]**: A fair coin has 1 bit of entropy, and the more loaded it is, the lower its entropy.

## Feedback

What this topic is made of, in the order the lessons teach it. *(Asked in past papers)* marks the parts the question bank has questions on.

- **[[control-theory/01-what-control-theory-is-1#Closed loop: measure, compare, correct|Open loop and closed loop]]**: Open loop acts without checking; closed loop measures the output and corrects the error.
- **[[control-theory/01-what-control-theory-is-1#What feedback buys you: disturbances and a wrong model|What feedback buys you]]**: Feedback rejects disturbances and copes with a model that isn't quite right.
- **[[control-theory/02-what-control-theory-is-2#What feedback costs|What feedback costs]]**: Feedback needs a sensor, can make a system unstable, and feeds sensor noise in.
- **[[control-theory/02-what-control-theory-is-2#Feedforward: acting before the error|Feedforward]]**: Feedforward acts on a disturbance you can measure before it causes an error.

Quick checks at the end of each lesson: [[control-theory/01-what-control-theory-is-1#Check your understanding|What Control Theory Is 1: The Feedback Loop]], [[control-theory/02-what-control-theory-is-2#Check your understanding|What Control Theory Is 2: Costs, Feedforward and Requirements]].

## Dynamic system variables

What this topic is made of, in the order the lessons teach it. *(Asked in past papers)* marks the parts the question bank has questions on.

- **[[control-theory/03-modelling-1#What a model is|What a model is]]**: A model is the set of equations that says how a system's variables change.
- **[[control-theory/03-modelling-1#The transfer function of the car|The transfer function]]**: The transfer function is the output over the input in the Laplace domain.
- **[[control-theory/03-modelling-1#Poles: the stability rule|Poles and stability]]**: A system is stable when every pole is in the left half of the s-plane.
- **[[control-theory/04-modelling-2#The RLC circuit|Electrical models]]**: Resistors, inductors and capacitors give the equations of a circuit.
- **[[control-theory/05-modelling-3#The three elements|Mechanical models]]**: Masses, springs and dampers give the equations of a mechanical system.
- **[[control-theory/06-modelling-4#The DC motor's equations|Rotational models and the DC motor]]**: Inertias, torsional springs and gears, and the DC motor's electrical and mechanical equations.
- **[[control-theory/07-modelling-5#Linearisation|Linearisation]]**: A non-linear model is replaced by a straight-line approximation around its operating point.

Quick checks at the end of each lesson: [[control-theory/03-modelling-1#Check your understanding|Modelling 1: From Physics to Transfer Functions]], [[control-theory/04-modelling-2#Check your understanding|Modelling 2: Transfer Functions of Electrical Circuits]], [[control-theory/05-modelling-3#Check your understanding|Modelling 3: Translational Mechanical Systems]], [[control-theory/06-modelling-4#Check your understanding|Modelling 4: Rotational Systems, Gears and the DC Motor]], [[control-theory/07-modelling-5#Check your understanding|Modelling 5: Linearisation and System Identification]].

## Relationships between a model's variables

What this topic is made of, in the order the lessons teach it. *(Asked in past papers)* marks the parts the question bank has questions on.

- **[[mechatronics/13-mechanical-system-elements#The mass, M|The mass]]**: A mass's force is mass times acceleration.
- **[[mechatronics/13-mechanical-system-elements#The spring, K|The spring]]**: A spring's force is stiffness times how far it is stretched.
- **[[mechatronics/13-mechanical-system-elements#The damper, f|The damper]]**: A damper's force is its coefficient times the speed difference across it.
- **[[mechatronics/13-mechanical-system-elements#Here are the three rotational elements|Rotational elements]]**: Inertia, torsional spring and rotational damper do the same jobs for turning motion.
- **[[mechatronics/13-mechanical-system-elements#The D operator: a shorthand|The D operator]]**: D stands for d/dt, so equations can be written and combined like algebra.

Quick checks at the end of each lesson: [[mechatronics/13-mechanical-system-elements#Check your understanding|Mechanical System Elements]].

## Writing the equations of a dynamic model network

What this topic is made of, in the order the lessons teach it. *(Asked in past papers)* marks the parts the question bank has questions on.

- **[[mechatronics/14-translational-systems#Step 1: the free-body diagram|The free-body diagram]]**: Draw every force on each mass.
- **[[mechatronics/14-translational-systems#Step 3: the mechanical network|The mechanical network]]**: A network diagram of the masses, springs and dampers, from which equations are read off.
- **[[mechatronics/14-translational-systems#The three-mass equations|A three-mass system]]**: One equation per mass, read straight from the network.

Quick checks at the end of each lesson: [[mechatronics/14-translational-systems#Check your understanding|Translational Systems: Free-Body Diagrams and Networks]].

## Representing a system model

What this topic is made of, in the order the lessons teach it. *(Asked in past papers)* marks the parts the question bank has questions on.

- **[[control-theory/09-block-diagrams-1#The elements of a block diagram|Block diagram elements]]**: Blocks, summing points and take-off points.
- **[[control-theory/09-block-diagrams-1#The feedback rule|Series, parallel and feedback]]**: Blocks in series multiply, in parallel add, and a feedback loop gives $\dfrac{G}{1 + GH}$.
- **[[control-theory/10-block-diagrams-2#The reduction procedure|Block diagram reduction]]**: Move summing and take-off points until the diagram collapses to one block.
- **[[control-theory/11-block-diagrams-3#Superposition: the procedure|Disturbances and superposition]]**: Find the output for each input on its own, then add them.

Quick checks at the end of each lesson: [[control-theory/09-block-diagrams-1#Check your understanding|Block Diagrams 1: Connections and the Feedback Rule]], [[control-theory/10-block-diagrams-2#Check your understanding|Block Diagrams 2: Reduction Rules]], [[control-theory/11-block-diagrams-3#Check your understanding|Block Diagrams 3: Multiple Inputs and Disturbances]].

## Solving system equations analytically

What this topic is made of, in the order the lessons teach it. *(Asked in past papers)* marks the parts the question bank has questions on.

- **[[control-theory/14-time-response-1#First-order systems|First-order systems]]**: A first-order system rises toward its final value with one time constant.
- **[[control-theory/14-time-response-1#Forced and natural response|Forced and natural response]]**: The natural response comes from the system itself and dies away; the forced response follows the input.
- **[[control-theory/14-time-response-1#Second-order systems: the two numbers|Second-order systems]]**: Damping ratio and natural frequency decide whether the response is slow, smooth or oscillating.
- **[[control-theory/14-time-response-1#Step response specifications|Step response specifications]]**: Rise time, peak time, overshoot and settling time describe a step response.
- **[[control-theory/15-time-response-2#Dominant poles|Dominant poles]]**: The poles closest to the imaginary axis decide how the system mostly behaves.

Quick checks at the end of each lesson: [[control-theory/14-time-response-1#Check your understanding|Time Response 1: First- and Second-Order Systems]], [[control-theory/15-time-response-2#Check your understanding|Time Response 2: Dominant Poles, Delay and Step Tests]].

## Free response of linear systems

What this topic is made of, in the order the lessons teach it. *(Asked in past papers)* marks the parts the question bank has questions on.

- **[[control-theory/14-time-response-1#First-order systems|First-order systems]]**: A first-order system rises toward its final value with one time constant.
- **[[control-theory/14-time-response-1#Forced and natural response|Forced and natural response]]**: The natural response comes from the system itself and dies away; the forced response follows the input.
- **[[control-theory/14-time-response-1#Second-order systems: the two numbers|Second-order systems]]**: Damping ratio and natural frequency decide whether the response is slow, smooth or oscillating.
- **[[control-theory/14-time-response-1#Step response specifications|Step response specifications]]**: Rise time, peak time, overshoot and settling time describe a step response.
- **[[control-theory/15-time-response-2#Dominant poles|Dominant poles]]**: The poles closest to the imaginary axis decide how the system mostly behaves.

Quick checks at the end of each lesson: [[control-theory/14-time-response-1#Check your understanding|Time Response 1: First- and Second-Order Systems]], [[control-theory/15-time-response-2#Check your understanding|Time Response 2: Dominant Poles, Delay and Step Tests]].

## Forced response of linear systems

What this topic is made of, in the order the lessons teach it. *(Asked in past papers)* marks the parts the question bank has questions on.

- **[[control-theory/14-time-response-1#First-order systems|First-order systems]]**: A first-order system rises toward its final value with one time constant.
- **[[control-theory/14-time-response-1#Forced and natural response|Forced and natural response]]**: The natural response comes from the system itself and dies away; the forced response follows the input.
- **[[control-theory/14-time-response-1#Second-order systems: the two numbers|Second-order systems]]**: Damping ratio and natural frequency decide whether the response is slow, smooth or oscillating.
- **[[control-theory/14-time-response-1#Step response specifications|Step response specifications]]**: Rise time, peak time, overshoot and settling time describe a step response.
- **[[control-theory/15-time-response-2#Dominant poles|Dominant poles]]**: The poles closest to the imaginary axis decide how the system mostly behaves.

Quick checks at the end of each lesson: [[control-theory/14-time-response-1#Check your understanding|Time Response 1: First- and Second-Order Systems]], [[control-theory/15-time-response-2#Check your understanding|Time Response 2: Dominant Poles, Delay and Step Tests]].

## About this page

The details come from the old UNILAG B.Sc. Systems Engineering curriculum. Where one line of the outline named several topics, each one is listed on its own. The topics are listed in the order you learn them, which is not always the order of the official outline. A topic marked *not written yet* has no lesson in the vault yet. The sub-topics under each topic come from its lessons; a topic whose lesson is still *Coming soon* gets its sub-topics once the lesson is written. *(Asked in past papers)* is only shown where a question bank has a question on it.

Back to [[old-unilag-systems-engineering/index|all courses]].
