---
id: 92dc5e6f-71c1-4c18-8273-a513a82913fd
---

# Biological Neural Networks

**An artificial neural network is a computing system built from many simple connected units, copied from the neurons of the brain, whose connection strengths are learned.**

## Before you start
<!-- bite: de8996c0-dea6-4aa8-8b24-c9e267d88f25 -->

You should have read [[bio-inspired-computing/01-what-bio-inspired-computing-is|01 — What Bio-Inspired Computing Is]].

After this lesson you will be able to:

1. name the parts of a biological neuron and match each to the part of an artificial neuron that copies it;
2. compute the output of an artificial neuron with a step or sigmoid activation, and explain the bias;
3. compare feedforward and feedback networks and the three kinds of learning, and apply Hebb's rule.

## What a biological neuron is
<!-- bite: 4857f3c4-3af4-4b19-a187-04684e315997 -->

How does a brain built from slow, noisy cells recognise a face in a blink? It wires billions of simple neurons together and lets the connections learn. Artificial neural networks copy that design, so start with the real neuron.

A **neuron** is a nerve cell that passes signals on. Its parts:

1. **Dendrites:** branches that receive signals from other neurons.
2. **Soma** (cell body): adds up the incoming signals. If the total passes a threshold, the neuron **fires**.
3. **Axon:** a long fibre that carries the output signal away.
4. **Synapses:** the junctions where an axon meets the next neuron's dendrites. Each synapse has a **strength**, and strengths change with use. That change is learning.

A brain has about 86 billion neurons, each joined to thousands of others. Each one is slow, but they all work at once: the brain is **massively parallel and distributed**.

## The artificial neuron
<!-- bite: 2624244c-b66d-4513-97a9-4a551d251ad4 -->

An artificial neuron copies the same plan:

| Biological | Artificial |
|---|---|
| dendrites | input connections $x_i$ |
| synapse strength | weight $w_i$ |
| soma | sum, $\text{net} = \sum w_i x_i + b$ |
| firing threshold | activation function $f$ and bias $b$ |
| axon | output, $f(\text{net})$, passed to the next neurons |

## Seeing the two neurons
<!-- bite: 50d3fcde-389a-4da8-8cf6-9ec0bb255b37 -->

![A biological neuron and the artificial neuron that copies it: dendrites bring in signals (inputs and weights), the cell body sums them (the sum and activation), the axon carries the output, and synapses set how strongly each signal counts (the weights).](images/bi-03-neuron.svg)

## Activation functions
<!-- bite: 293a604c-ebdf-4ee6-9057-8801c0c4eea3 -->

The activation function decides how strongly the neuron responds to its net input:

1. **Step (threshold):** output 1 if net $\ge \theta$, else 0. This is the McCulloch–Pitts neuron of 1943.
2. **Sigmoid:** $f = \dfrac{1}{1 + e^{-\text{net}}}$, a smooth step from 0 to 1. Its slope is $f(1 - f)$, which backpropagation uses.
3. **tanh:** a smooth step from −1 to 1.
4. **Gaussian:** $f = a\,e^{-(\text{net} - b)^2/(2c^2)}$, a bell that responds most near one value.
5. **ReLU:** $\max(0, \text{net})$, common in deep networks.

## Worked example 1: a neuron that computes AND
<!-- bite: e90bd5a2-93e4-4b4f-8948-3b02d37256ff -->

**Formula.** Step neuron: output $= 1$ if $w_1x_1 + w_2x_2 \ge \theta$, else $0$.

**What we know:** $w_1 = w_2 = 1$ and inputs of 0 or 1. **What we want:** the outputs for $\theta = 2$ and for $\theta = 1$.

**Put in the values:** the sums are 0, 1, 1 and 2 for the inputs (0,0), (0,1), (1,0), (1,1). With $\theta = 2$ only (1,1) fires: outputs **0, 0, 0, 1**, which is **AND**. With $\theta = 1$ any 1 fires: **0, 1, 1, 1**, which is **OR**.

Changing only the threshold changed the logic. That is what learning tunes.

## Seeing worked example 1
<!-- bite: 372b7d66-12d3-402d-934b-b5e7e6f3547e -->

![A McCulloch-Pitts neuron with both weights 1: with threshold 2 it fires only for inputs (1, 1), which is AND; lowering the threshold to 1 makes it fire for any 1, which is OR.](images/bi-03-and-or.svg)

## Worked example 2: a sigmoid neuron and its bias
<!-- bite: b4528bdf-4ccf-4baa-a955-e687596227f9 -->

**Formula.** $\text{net} = \sum w_i x_i + b$; output $= \dfrac{1}{1 + e^{-\text{net}}}$.

**What we know:** inputs $x = (2, 1)$, weights $w = (0.6, -0.3)$, bias $b = 0.1$. **What we want:** the output, then the output if the bias is $-1.4$ instead.

**Put in the values:** $\text{net} = 0.6(2) - 0.3(1) + 0.1 = \mathbf{1.0}$, so the output is $1/(1 + e^{-1}) = \mathbf{0.7311}$. With $b = -1.4$: $\text{net} = -0.5$ and the output is $\mathbf{0.3775}$.

## Seeing worked example 2
<!-- bite: 8b39481a-d2fe-4d04-b7de-1c9c4aa8c573 -->

![Worked example 2: the same neuron with bias 0.1 has net input 1.0 and output 0.7311; with bias -1.4 the net input drops to -0.5 and the output to 0.3775. The bias slides the neuron along the sigmoid.](images/bi-03-bias.svg)

## Why the bias matters
<!-- bite: 8aee0001-b648-4ee5-97f3-0c143b8714ca -->

The **bias** shifts the point where the neuron switches on, like moving the firing threshold of a real neuron. A neuron with no bias always gives $f(0)$ when every input is 0, and its decision boundary $\sum w_i x_i = 0$ must pass through the origin. With a bias, the boundary can sit anywhere, and the output for zero input can be anything.

## Networks: feedforward and feedback
<!-- bite: 71cadead-8758-426b-b05b-697a672a078e -->

1. **Feedforward:** signals go one way, from inputs through hidden layers to outputs, with no loops. A **single-layer** network has only inputs and outputs and can only separate classes with a straight line; a **multilayer perceptron** adds hidden layers and can learn curved boundaries.
2. **Feedback (recurrent):** some outputs loop back as inputs, so the network has memory. Hopfield networks and LSTMs are examples; they suit sequences such as speech.

## How networks learn
<!-- bite: ff8e5958-4098-4a3e-9c44-8817236cc60c -->

1. **Supervised:** each input comes with a target answer, and the weights are changed to shrink the error, by error correction or backpropagation. See [[machine-learning/08-deep-learning/06-backpropagation-by-hand|Backpropagation by Hand]].
2. **Unsupervised:** there are no targets; the network finds structure, as a Kohonen self-organising map does when it groups similar inputs.
3. **Reinforcement:** the network gets only a reward or penalty, not the right answer.

The oldest rule, **Hebb's rule** (1949), copies synapses directly. It was later summed up as "cells that fire together wire together". $\Delta w = \eta\,x\,y$: a weight grows when its input and the neuron's output are both active.

## Worked example 3: Hebb's rule
<!-- bite: 406fa313-7d36-4cdf-b58f-fa6a3415a7ec -->

**Formula.** $\Delta w = \eta\,x\,y$, then $w \leftarrow w + \Delta w$.

**What we know:** a weight $w = 0.5$, learning rate $\eta = 0.1$. **What we want:** the new weight when input and output are both 1, and when the input is 1 but the output is 0.

**Put in the values:** both active: $\Delta w = 0.1 \times 1 \times 1 = 0.1$, so $w = \mathbf{0.6}$. Output silent: $\Delta w = 0$, so $w$ stays $\mathbf{0.5}$. Only connections that are used together get stronger.

## Your turn: design a neuron
<!-- bite: b3ba74ad-4d41-4c66-9d89-c16875df1f47 -->

A step neuron fires when $\text{net} \ge 0$, with $w_1 = w_2 = 0.5$ and bias $b = -0.7$. Find its outputs for the four input pairs, and name the logic.

<details><summary>Check</summary>

The nets are $-0.7$, $-0.2$, $-0.2$ and $0.3$, so the outputs are 0, 0, 0, 1: AND.

</details>

## Common pitfalls and limits
<!-- bite: 74076d2f-a6cf-45ed-a463-409e52440b34 -->

1. **Forgetting the bias in the net input.** $\text{net} = \sum w_i x_i + b$.
2. **Treating one perceptron as all-powerful.** A single layer can't learn XOR; that needs a hidden layer.
3. **Thinking artificial neurons are realistic.** Real neurons send timed spikes and use chemistry; the artificial one keeps only the "weighted sum and threshold" idea.
4. **Confusing feedback networks with backpropagation.** Backpropagation trains feedforward networks; "feedback" is about loops in the wiring.

## Check your understanding
<!-- bite: ef7410fd-71a5-4a2b-88c2-fa5c336d41d8 -->

Try each one before you open the answer.

1. <!-- q: mcq id="1c9e4b7a-5f3d-4a28-8b61-7e2d9c4f0a36" -->
   Which part of an artificial neuron copies the strength of a synapse?

   - [ ] The activation function
   - [x] The weight
   - [ ] The output
   - [ ] The sum

   <details><summary>Answer</summary>

   The weight: it sets how strongly each input counts, as a synapse's strength does.

   </details>

2. <!-- q: exact id="8f2a6d3e-1b9c-4e74-a5d0-3c7f8b2e6a19" answer="0.5" -->
   A neuron has inputs $(1, 0.5)$, weights $(0.2, 0.4)$ and bias $0.1$. What is its net input?

   <details><summary>Answer</summary>

   $0.2(1) + 0.4(0.5) + 0.1 = 0.5$.

   </details>

3. <!-- q: mcq id="d5b7e1f9-6c2a-4b83-9f04-1a8e3d6c2b57" -->
   Which network has loops that let it remember earlier inputs?

   - [ ] A single-layer perceptron
   - [ ] A multilayer perceptron
   - [x] A recurrent (feedback) network
   - [ ] A McCulloch–Pitts neuron

   <details><summary>Answer</summary>

   A recurrent network: its outputs feed back as inputs.

   </details>

4. <!-- q: mcq id="2e8c5a1d-9f6b-4d37-b2a4-6f1c9e7d3a80" -->
   A network is shown thousands of photos with no labels and groups similar ones together. What kind of learning is it?

   - [ ] Supervised
   - [x] Unsupervised
   - [ ] Reinforcement
   - [ ] Hebbian only

   <details><summary>Answer</summary>

   Unsupervised: there are no target answers, only structure to find.

   </details>

5. <!-- q: open id="7a4f9c2e-3d8b-4f15-a6e1-9b2d5c8f4e03" -->
   Give two ways a biological neural network differs from an artificial one.

   <details><summary>Answer</summary>

   Any two of: real neurons send timed spikes rather than steady numbers; the brain has about 86 billion neurons with thousands of links each; real learning uses chemistry at the synapses, not gradient descent; the brain keeps working when cells die, while small networks can break when weights change.

   </details>

## Before moving on
<!-- bite: 4e2c2d33-2886-4738-8740-f0f2dd84d2a4 -->

You can match the parts of a real and an artificial neuron, compute a neuron's output, explain the bias, and name the kinds of network and learning. **Next:** [[bio-inspired-computing/07-particle-swarm-optimisation|07 — Particle Swarm Optimisation]] ([[bio-inspired-computing/04-models-in-computational-neuroscience|lesson 04]] to [[bio-inspired-computing/06-biological-computation-in-bioinformatics|lesson 06]] are not written yet).

## Related
<!-- bite: 14a3f80b-06ba-4e2f-9348-de43982af8aa -->

- [[machine-learning/08-deep-learning/04-neural-network-fundamentals-1|Neural Network Fundamentals 1]]: artificial networks in depth.
- [[machine-learning/08-deep-learning/06-backpropagation-by-hand|Backpropagation by Hand]]: one full training step.
- [[bio-inspired-computing/index|Bio-Inspired Computing]]

## About this lesson
<!-- bite: 1a1e8f72-9e83-4007-9b6a-eca1886ee5c6 -->

**Level:** Beginner. **Covers:** the biological neuron, the artificial neuron and the analogy between them, activation functions, the bias, feedforward and feedback networks, the three kinds of learning, and Hebb's rule.

**Source:** the author's SSG 438 study notes on artificial neural networks. The worked examples use fresh numbers. Every number is asserted in `scripts/diagrams/bio_inspired_ssg438.py`, which also draws the pictures.
