---
id: 1733f02f-3926-4357-a966-ac8c636ac80d
---

# What Bio-Inspired Computing Is

How do ants find the shortest path, or a species adapt to a new climate, with no one in charge? Bio-inspired computing copies those tricks to solve hard problems. This lesson covers the biology the algorithms borrow: emergence, cooperation, self-organisation and adaptation.

## Before you start
<!-- bite: 82768864-ee63-4c83-969b-b829141810ab -->

No earlier lesson is needed. It helps to know what an optimisation problem is: finding the best answer among very many.

After this lesson you will be able to:

1. define emergence, tell weak from strong emergence, and list the conditions it needs;
2. explain the ways cooperation evolves, apply Hamilton's rule, and name the three kinds of symbiosis;
3. describe self-organisation and adaptation, compute relative fitness, and match each idea to the algorithm that copies it.

## What bio-inspired computing is
<!-- bite: f00be132-f5ba-4754-941e-26d71a608d78 -->

**Bio-inspired computing** is designing algorithms by copying how living things solve problems. Nature has had billions of years to find methods that work without a central plan, with noisy parts, and in changing surroundings.

The main families, and where this vault teaches them:

1. **Evolution** → genetic algorithms: [[artificial-intelligence/03-heuristic-search/11-genetic-algorithms|Genetic Algorithms]].
2. **Swarms** → particle swarm and ant colony optimisation: lesson 07 of this subject.
3. **Brains** → artificial neural networks: lesson 03 of this subject.
4. **Learning in groups** → teaching-learning-based optimisation: lesson 08 of this subject.

## Emergence
<!-- bite: 33b9a38c-33e9-41de-9b3b-b2561ddf4f40 -->

**Emergence** happens when a whole has properties that none of its parts has alone. A traffic jam moves backwards while every car moves forwards; temperature belongs to a gas, not to one molecule.

1. **Weak emergence:** the property can, in principle, be worked out or simulated from the parts' rules, even if it surprises us. Flocks and cellular automata are examples.
2. **Strong emergence:** the property cannot be reduced to the parts, even in principle. Consciousness is the usual claimed example.

Emergence usually needs **many interacting agents**, **strong non-linearity**, **feedback**, and a system that **self-organises** towards stable patterns called **attractors**.

## Seeing emergence
<!-- bite: 028b3098-668b-4157-8777-f913a56dc930 -->

![Emergence: each bird follows three local rules (keep apart, match heading, stay close), and the flock shape appears at the level of the group, though no bird is following a flock plan.](images/bi-01-flock.svg)

## Cooperation
<!-- bite: 1b22c490-28d0-40c2-b291-66827042d55d -->

**Cooperation** is when the parts of a system work together to produce its global behaviour: ants building a nest, wolves hunting, meerkats taking turns on guard. Helping others costs the helper, so biology explains why it survives in four main ways:

1. **By-product benefits:** helping is a side effect of acting in your own interest, as when hunting in a pack catches more food for each hunter.
2. **Enforcement:** cheats are punished or policed, so cooperating pays.
3. **Limited dispersal:** relatives stay close together, so help mostly lands on kin.
4. **Kin discrimination:** individuals recognise relatives and help them. A "green-beard" gene that both marks its carriers and makes them help each other is a special case.

## Hamilton's rule
<!-- bite: ea2f0928-6060-4080-8255-51a555e026d5 -->

Helping a relative can still pass on your genes, because relatives share them. **Hamilton's rule** says helping is favoured when $rB > C$, where $r$ is the **relatedness** (the chance a gene is shared: 0.5 for full siblings, 0.25 for half-siblings, 0.125 for first cousins), $B$ is the benefit to the receiver and $C$ is the cost to the helper, both counted in offspring.

## Worked example 1: help a sibling or a cousin?
<!-- bite: 4cdbeb88-8308-4cc1-b904-7bbc5db4708b -->

**Formula.** Help if $rB > C$.

**What we know:** helping gives the receiver $B = 3$ extra offspring and costs the helper $C = 1$ offspring. **What we want:** whether helping a full sibling ($r = 0.5$) and a cousin ($r = 0.125$) is favoured.

**Put in the values:** sibling: $rB = 0.5 \times 3 = \mathbf{1.5} > 1$, so **help**. Cousin: $rB = 0.125 \times 3 = \mathbf{0.375} < 1$, so **don't**. For a cousin to be worth helping, $B$ would have to exceed $C/r = 8$ times the cost.

## Seeing worked example 1
<!-- bite: 3ce2c157-0942-4ef1-994b-4c253fe84e26 -->

![Hamilton's rule: helping pays when r times B is bigger than C. For a full sibling, r B = 0.5 x 3 = 1.5, above the cost of 1; for a cousin, r B = 0.125 x 3 = 0.375, below it.](images/bi-01-hamilton.svg)

## Symbiosis
<!-- bite: bac660a2-330a-4145-8219-dbaa35e8806b -->

**Symbiosis** is a close, long-lasting relationship between two different species. There are three kinds, named by who gains and who loses:

1. **Mutualism:** both benefit. Bees get nectar; flowers get pollinated.
2. **Commensalism:** one benefits and the other is unaffected. A remora rides with a shark and eats its scraps.
3. **Parasitism:** one benefits and the other is harmed. A tapeworm feeds on its host.

## Self-organisation
<!-- bite: 5c10a2dd-e457-4faf-be9e-318f515e2bac -->

**Self-organisation** is order arising from local interactions, with **no central controller**. The system settles into an attractor, and its parts become coordinated.

1. **Order from noise** (von Foerster): random disturbances get amplified into structure.
2. **Complexity from noise** (Atlan): noise drives the system to more complex organisation.
3. **Order through fluctuations** (Prigogine): far from equilibrium, a system can form **dissipative structures**, such as the hexagonal cells in a heated pan of oil.

Swarm algorithms use the same four ingredients: positive feedback, negative feedback, randomness and many interactions.

## Adaptation and fitness
<!-- bite: 6ee885e8-090b-48b8-849c-ea1e00e20fe7 -->

1. **Adaptation** looks **back**: a trait shaped by past natural selection, such as a cactus's spines. It shows as changes in behaviour, genetic change through selection, **co-adaptation** (two species evolving together, like predator and prey), and **mimicry** (looking like a harmful or unpleasant species).
2. **Fitness** looks **forward**: how well a type is expected to reproduce.
3. **Relative fitness** compares types: $w = \dfrac{\text{offspring of this type}}{\text{offspring of the best type}}$.
4. Under selection, a type's share changes as $p' = \dfrac{p\,w}{\bar w}$, where $\bar w$ is the population's average fitness.

## Worked example 2: relative fitness and one generation
<!-- bite: ba71a75e-a6df-4990-8e1a-01f344a3e757 -->

**Formula.** $w_A = \dfrac{\text{offspring of A}}{\text{offspring of B}}$; $\bar w = p\,w_A + (1 - p)\,w_B$; $p' = p\,w_A/\bar w$.

**What we know:** type A leaves 40 offspring per 100 adults, type B leaves 50, and A is half the population ($p = 0.5$). **What we want:** A's relative fitness, and its share next generation.

**Put in the values:** $w_A = 40/50 = \mathbf{0.8}$ and $w_B = 1$. Then $\bar w = 0.5(0.8) + 0.5(1) = 0.9$, so $p' = 0.5 \times 0.8/0.9 = \mathbf{0.444}$.

A genetic algorithm's roulette wheel does exactly this: fitter chromosomes take a bigger share of the next generation.

## Seeing worked example 2
<!-- bite: ae308b51-4eeb-4cd5-8445-e5dca378d21c -->

![Selection by relative fitness: type A has 0.8 the fitness of type B, so its share falls from 0.5 to 0.444 after one generation, 0.390 after two, and below 0.1 after ten.](images/bi-01-selection.svg)

## Your turn: a half-sibling
<!-- bite: 0f9b0490-c9e4-4a1c-a7af-d1d4e2ba1c47 -->

Helping a half-sibling ($r = 0.25$) gives them $B = 6$ extra offspring at a cost of $C = 1$. Is helping favoured?

<details><summary>Check</summary>

$rB = 0.25 \times 6 = 1.5 > 1$, so yes.

</details>

## Common pitfalls and limits
<!-- bite: 645aca65-d493-4cb3-a68b-b71f5557836c -->

1. **Calling every surprise "strong emergence".** If it can be simulated from the parts' rules, it is weak emergence.
2. **Mixing up adaptation and fitness.** Adaptation is a trait shaped by the past; fitness predicts the future.
3. **Using raw offspring counts as relative fitness.** Divide by the best type's count.
4. **Treating commensalism as mutualism.** In commensalism one side is unaffected, not helped.
5. **Expecting algorithms to copy biology exactly.** They borrow the idea, not the detail: a genetic algorithm has no real genes.

## Check your understanding
<!-- bite: f8000257-b748-446f-97fc-d0a5cac4313f -->

Try each one before you open the answer.

1. <!-- q: mcq id="5c2e8a4f-1b7d-4e39-9a06-3f8d2c6b1e75" -->
   A flock's shape can be produced in a simulation from three simple rules for each bird. What kind of emergence is it?

   - [x] Weak emergence
   - [ ] Strong emergence
   - [ ] Not emergence at all
   - [ ] Symbiosis

   <details><summary>Answer</summary>

   Weak emergence: the group property can be derived or simulated from the parts' rules.

   </details>

2. <!-- q: mcq id="a7f3d1b9-4e2c-4c85-b6a0-8d5e1f9c3b42" -->
   A remora rides with a shark and eats its scraps; the shark is unaffected. What is this?

   - [ ] Mutualism
   - [x] Commensalism
   - [ ] Parasitism
   - [ ] Kin selection

   <details><summary>Answer</summary>

   Commensalism: one benefits, the other is neither helped nor harmed.

   </details>

3. <!-- q: mcq id="e4b9c2f6-7a1d-4f53-8c3e-2b6a9d1f5e08" -->
   Helping a full sibling gives them $B = 1.5$ offspring at a cost of $C = 1$. By Hamilton's rule, is it favoured?

   - [ ] Yes, because $B > C$
   - [x] No, because $rB = 0.75 < 1$
   - [ ] Yes, because $r = 0.5$
   - [ ] It can't be decided

   <details><summary>Answer</summary>

   No: $0.5 \times 1.5 = 0.75$, which is less than the cost of 1.

   </details>

4. <!-- q: exact id="3d8a6f2c-9e5b-4a17-b4f1-6c0e8a2d7b93" answer="0.5" -->
   Type A leaves 30 offspring and the best type leaves 60. What is A's relative fitness?

   <details><summary>Answer</summary>

   $30/60 = 0.5$.

   </details>

5. <!-- q: open id="f6c1a8e3-2d4b-4b70-9e52-7a3f1c8d4e69" -->
   Name the four ingredients of self-organisation, and say what each does in a swarm algorithm.

   <details><summary>Answer</summary>

   Positive feedback spreads good finds (more ants follow a strong trail); negative feedback stops the group piling up or a trail lasting for ever (evaporation); randomness keeps the group exploring; and many interactions share information between agents.

   </details>

## Before moving on
<!-- bite: 2e2b1c90-7a86-46ab-bd7d-cba9bb33f21d -->

You can explain emergence, cooperation, symbiosis, self-organisation and adaptation, and apply Hamilton's rule and relative fitness. **Next:** [[bio-inspired-computing/03-biological-neural-networks|03 — Biological Neural Networks]] (lesson 02, on embodiment, is not written yet).

## Related
<!-- bite: 3e192f0a-0593-46e3-9c21-68e91a02362d -->

- [[machine-learning/11-other-architectures/04-self-organising-systems-1|Self-Organising Systems 1]]: self-organisation in machine learning.
- [[bio-inspired-computing/index|Bio-Inspired Computing]]

## About this lesson
<!-- bite: 41983163-31d5-416a-a1ec-1066f809bf8c -->

**Level:** Beginner. **Covers:** what bio-inspired computing is and its families, emergence, cooperation and Hamilton's rule, symbiosis, self-organisation, adaptation and relative fitness.

**Source:** the author's SSG 438 study notes on emergence, cooperation and adaptation. The worked examples use fresh numbers. Every number is asserted in `scripts/diagrams/bio_inspired_ssg438.py`, which also draws the pictures.
