---
id: 7a130978-80a6-482b-810b-50b818ec9161
---

# Self-Organising Systems 3: Swarms, Uses and Limits

Swarms of simple agents solve problems together, and self-organising methods turn up all over AI.

## Before you start
<!-- bite: bab49367-4287-4b6b-a1cc-7754ef97c331 -->

Read [[machine-learning/11-other-architectures/05-self-organising-systems-2|Self-Organising Systems 2]] first. You need the two feedback loops from [[machine-learning/11-other-architectures/04-self-organising-systems-1|Self-Organising Systems 1]].

After this lesson you will be able to:

- explain how ant colony optimisation finds a short path, using positive and negative feedback;
- say how particle swarm optimisation searches;
- list where self-organisation is used in AI, with a case study for each;
- give the advantages and challenges of self-organising systems.

## What swarm intelligence is
<!-- bite: 493e8497-d7fd-41e2-bcc5-53f9e6dafbad -->

The self-organising map used one rule on a grid of nodes. Swarm intelligence uses the same idea with many moving agents: ants, birds, or particles in a space of possible answers. This part shows two swarm methods, where self-organisation is used, and what is good and hard about it.

Next: the two famous swarm methods.

## Swarm intelligence
<!-- bite: e01791b1-9a5f-4796-93b7-fa40d3a815ee -->

**Swarm intelligence** is the collective behaviour of decentralised systems, such as flocks of birds or schools of fish, turned into algorithms. Two are famous:

1. **Ant colony optimisation (ACO).** This is inspired by how ants find short paths to food. Each ant leaves a chemical trail called **pheromone** as it walks. Ants on a shorter path get back sooner, so that path collects pheromone faster, so more ants choose it, so it collects even more: **positive feedback**. Pheromone also slowly evaporates, so a long, unused path fades away: **negative feedback**. Together they make the colony settle on the shortest path, and no ant ever compared the paths.
2. **Particle swarm optimisation (PSO).** This was introduced by Kennedy and Eberhart in 1995. Many "particles" fly around the space of possible answers. Each one is pulled towards the best answer it has found itself and the best answer any particle has found. The swarm closes in on a good answer.

Notice the two feedback loops from part 1 doing exactly the jobs we gave them.

## Seeing ants find the short path
<!-- bite: 70fe8ddf-229d-45f5-87ab-1a2b2bdcaf9b -->

![Ant colony optimisation, measured: 20 ants a step choose between a short path and one twice as long, in proportion to the pheromone on each. Each ant leaves pheromone, more on the short path because it gets back sooner, and 10% of all pheromone evaporates each step. The share choosing the short path starts at 0.50 and reaches 0.99 after 60 steps: positive feedback builds the short path, evaporation clears the long one](../images/sweep-sos-aco.svg)

Measured: 20 ants a step choose between a short path and one twice as long, in proportion to the pheromone on each, and 10% of the pheromone evaporates each step. The share taking the short path starts at 0.5 and reaches 0.99. No ant ever compared the two paths.

## Applications in AI
<!-- bite: 0f716b7b-5812-4a81-9a59-38c19cfe88e1 -->

Self-organising ideas show up all over AI:

1. **Clustering algorithms**: grouping similar data points in data mining.
2. **Robotics**: robots use self-organising principles for navigation and for sharing out tasks.
3. **Swarm intelligence**: algorithms like particle swarm optimisation and ant colony optimisation.
4. **Neural networks**: self-organising maps for clustering and visualisation.
5. **Decentralised systems**: blockchain is an example of decentralised consensus, many computers agreeing on one record with no central bank in charge.
6. **Autonomous agents**: robots and multi-agent systems using self-organisation to share out tasks.

## Case studies
<!-- bite: 2b6133c2-dc2f-485b-9a98-d325f230b407 -->

Four well-known cases, one for each big idea:

1. **Ant colony optimisation**: inspired by the behaviour of ants finding efficient paths, and used for routing problems like delivery routes and network traffic.
2. **Swarm intelligence**: the collective behaviour of decentralised systems, such as flocks of birds or schools of fish.
3. **Self-organising maps**: invented by Teuvo Kohonen. One example is clustering customer data for market segmentation, so customers who buy alike land on nearby spots of the map.
4. **Swarm robotics**: for example, collective search and rescue using swarms of drones, where each drone covers its own patch and they spread out without a central pilot.

## Advantages and challenges
<!-- bite: c76b7cee-2aa5-46e7-b76a-6e9737e1276a -->

Self-organising systems have three big advantages:

1. **Scalability**: they handle large systems efficiently, because no central controller has to keep track of everything.
2. **Robustness**: they tolerate the failure of individual parts. Lose a few birds and the flock still flies.
3. **Adaptability**: they learn and evolve as the environment changes.

And three challenges, which you should know just as well:

1. **They are hard to understand and control.** The order is emergent, so you can't point to one line of code that caused a behaviour, and groupthink shows it can go wrong.
2. **Scalability issues and computational cost in large systems.** Many parts talking to their neighbours means a lot of computation.
3. **Balancing efficiency and adaptability.** A system that settles fast may struggle to change, and one that keeps changing may never settle.

## Where it is going
<!-- bite: 71dea552-fb67-4c87-a1b1-5214d2bb4fc2 -->

The future directions are:

1. **Hybrid approaches** that combine self-organisation with traditional AI techniques.
2. **New self-organising algorithms and models.**
3. **Applying self-organising systems to real-world problems**, from robotics to healthcare.

The big promise: by understanding and harnessing emergence, we can build AI that learns, adapts and evolves on its own.

## Check your understanding
<!-- bite: 8f5c5eac-23d2-422c-95c4-1f9c3c384cc5 -->

Try each one before you open the answer.

1. <!-- q: open id="d8879b69" -->
   In ant colony optimisation, which part is positive feedback and which part is negative feedback?

   <details><summary>Answer</summary>

   Positive feedback: a shorter path gets pheromone faster, which attracts more ants, which adds more pheromone. Negative feedback: pheromone evaporates, so unused paths fade away.

   </details>

2. <!-- q: mcq id="ad39791f" -->
   A drone swarm keeps searching after three of its twenty drones crash. Which advantage of self-organising systems is this?

   - [ ] Scalability
   - [x] Robustness
   - [ ] Adaptability

   <details><summary>Answer</summary>

   Robustness: the system tolerates the failure of individual parts.

   </details>

3. <!-- q: open id="8893ed3d" -->
   Give two challenges of self-organising systems.

   <details><summary>Answer</summary>

   Any two of: they are hard to understand and control because the order is emergent; they can have scalability problems and high computational cost in large systems; and it is hard to balance settling efficiently against staying adaptable.

   </details>

## Before moving on
<!-- bite: ef95d0e6-b97b-4a07-8f5c-5cbd09983ffc -->

You're done when you can explain ant colony optimisation with its two feedback loops, and give one advantage and one challenge of self-organising systems.

The short version: swarms like ACO and PSO find good answers through positive and negative feedback. Self-organising systems scale, survive failures and adapt, but they are hard to understand and control.

**Next:** [[machine-learning/11-other-architectures/07-rational-decision-making-1|Rational Decision Making 1]]. Self-organising systems let good choices emerge from many parts. The next lesson looks at the other way: one decision maker choosing the best option on purpose, by weighing costs and benefits.

## About this lesson
<!-- bite: dc06a5f3-7db9-4f0d-9e32-c8d110d66cb7 -->

**Level:** Intermediate. Part 3 of 3 on self-organising systems. **Covers:** swarm intelligence (ACO and PSO), applications, case studies, advantages, challenges and future directions. **Source:** SSG 518 (Introduction to Artificial Intelligence Systems), Module 2: Self-Organising System, class slides. The explanation of how ACO and PSO work was added to make the slides' points concrete. The slides' references: Bonabeau, Dorigo and Theraulaz (1999), Holland (1992), Kennedy and Eberhart (1995), Strogatz (2003), Parunak (1999), Wolfram (2002), Mitchell (1996), Langton (1990). Split from the longer lesson on 2026-12-04, so each part fits one sitting.
