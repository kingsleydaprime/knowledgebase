---
id: 9c4ec56b-82da-4951-9b52-3b804e8bdaca
---

# Designing an Architecture

Designing an architecture means deciding the shape of the model before training it.

## What designing an architecture means
<!-- bite: 4b804e4b-6408-4ba6-8264-3543437a8fda -->

Everything so far in this vault has been about using an existing architecture — a pretrained LLM, a standard CNN. Designing your own means deciding the shape of the function itself (see [[machine-learning/01-foundations-of-ml/02-what-is-a-model|what-is-a-model]]): how many layers, what type, how they connect — before any training happens at all. This is a genuinely different skill from using existing models well, and a much rarer one to actually need.

Next: start from the data's structure, then the basic levers.

## Start from the data's structure, not from a blank page
<!-- bite: ddc7b747-7748-4c44-a0a3-3195f59f4b4b -->

The type of data almost always dictates the broad architecture family, echoing [[ai-engineering/01-the-ai-engineer-role|choosing-the-right-ai-tool]] but one level more specific:
- Grid-structured data (images) → convolutional layers (see [[01-cnns|cnns]]) or vision transformers.
- Sequential data (text, time series, audio) → transformers (attention-based, see [[ai-engineering/02-how-llms-work/index|llms]]) or, for smaller-scale sequence tasks, recurrent architectures.
- Unordered, tabular data → plain fully-connected layers are often sufficient, or classic ML entirely (see [[ai-engineering/03-the-model-landscape|other-model-types]]) — a custom deep architecture is frequently the wrong tool here.
- Graph-structured data (molecules, social networks) → graph neural networks, a more specialized architecture family not covered elsewhere in this vault yet.

## Seeing data shape lead to architecture
<!-- bite: 8102f588-7fa1-4b42-8cec-646a96d74d67 -->

![Start from the shape of the data. Images are grids of pixels: convolutional layers or vision transformers. Text, time series and audio are sequences: transformers, or recurrent layers for small tasks. Tables have unordered columns: plain fully-connected layers, or classic ML. Molecules and social networks are graphs: graph neural networks](../images/sweep-arch-families.svg)

The four shapes of data in the list above, each with the family of layers that fits it.

## Depth and width — the basic levers
<!-- bite: d5c9e7bc-78ab-4643-986f-52ffdb62014f -->

- **Depth** (number of layers) — more depth lets the network represent more complex, hierarchical patterns (as seen in CNNs progressing from edges to objects, [[01-cnns|cnns]]), but increases training difficulty (vanishing/exploding gradients, see [[03-chain-rule|chain-rule]]) and compute cost.
- **Width** (size of each layer) — more width increases a layer's capacity to represent patterns at that stage, at a direct parameter-count and compute cost (see [[02-matrices|matrices]] for why layer shape determines parameter count).

There's no formula that hands you the right depth/width for a new problem — the practical approach is starting from an existing, well-tested architecture in the same general family and adjusting from there, rather than designing from first principles.

## Seeing what depth and width cost
<!-- bite: 9bf5cf68-b1ea-43ac-a076-afa81997f51b -->

![Depth and width cost parameters, counted for a network that reads a 28 by 28 image (784 numbers) and outputs 10 classes. Two hidden layers, widening from 64 to 512: 55,050, 118,282, 269,322, 669,706 parameters; doubling the width roughly doubles to quadruples the count. Width 256, deepening from 1 to 4 layers: 203,530, 269,322, 335,114, 400,906; each extra layer adds 256 × 256 + 256 = 65,792](../images/sweep-arch-params.svg)

Parameter counts for a network that reads a 28 × 28 image and outputs 10 classes. Widening two hidden layers from 64 to 512 takes it from 55k to 670k parameters. Each extra layer of width 256 adds 65,792.

## Building blocks worth knowing by name
<!-- bite: 28608575-75a7-47e5-86a9-39b85ceb50bb -->

- **Residual/skip connections** — let a layer's input bypass straight to a later layer in addition to going through the normal path, directly counteracting the vanishing-gradient problem in very deep networks by giving gradients a shorter path back during backpropagation.
- **Normalization layers** (batch norm, layer norm) — rescale activations partway through the network, stabilizing training and often allowing higher learning rates than would otherwise be usable.
- **Attention** (see [[ai-engineering/02-how-llms-work/index|llms]]) — lets a layer weigh how much every part of its input should influence every other part, rather than only processing local neighborhoods (convolution) or a fixed sequential order (older recurrent architectures).

Most modern successful architectures are combinations of these well-understood building blocks arranged for a specific data shape, rather than a wholly novel mechanism invented from scratch — genuinely new building blocks are rare, research-level contributions.

## Prototyping small before scaling up
<!-- bite: 1d16864c-0530-44c4-81fa-aea3dde15961 -->

Test a new architecture idea on a small version of the real problem first — fewer layers, a smaller dataset subset, fewer training steps — to catch basic bugs (shape mismatches, a loss that won't decrease at all) cheaply, before committing to a full-scale, expensive training run. A architecture that can't overfit a tiny handful of examples almost certainly has a bug, not a genuine capacity limitation — that's a useful, cheap sanity check before scaling up.

## Gotchas
<!-- bite: 5f36ed60-ca52-438f-a6c3-85cf60323990 -->

- A model too small to represent the underlying pattern at all will underfit no matter how it's trained (see [[machine-learning/05-model-evaluation/06-overfitting-and-regularization-1|overfitting-and-regularization]]) — increasing depth/width is diagnostic here, not just a performance knob.
- Designing an elaborate, novel architecture before confirming a much simpler, standard one genuinely fails on your problem is a common overengineering trap — always establish a simple baseline first.

## Check your understanding
<!-- bite: f47343c8-f763-4a46-b8c2-9599d09b618c -->

Try each one before you open the answer.

1. <!-- q: mcq id="51f52627" -->
   Your data is molecules and social networks. Which architecture family fits?

   - [ ] Convolutional layers
   - [ ] Transformers
   - [x] Graph neural networks
   - [ ] Plain fully-connected layers

   <details><summary>Answer</summary>

   Graph neural networks, for graph-shaped data. Images go to CNNs or vision transformers, sequences to transformers, and tabular data to fully-connected layers or classic ML.

   </details>

2. <!-- q: gap id="95687dcd" answers="depth;width" -->
   Fill in the gaps. The two basic levers are ___ (the number of layers) and ___ (the size of each layer).

   <details><summary>Answer</summary>

   Depth, then width. More depth means more hierarchical patterns but harder training. More width means more capacity at a direct parameter and compute cost.

   </details>

3. <!-- q: mcq id="1fef78cf" -->
   Which building block gives gradients a shorter path back through a very deep network?

   - [x] Residual (skip) connections
   - [ ] Pooling
   - [ ] Dropout

   <details><summary>Answer</summary>

   Residual connections. They let a layer's input bypass straight to a later layer, which counteracts vanishing gradients.

   </details>

4. <!-- q: mcq id="4a62606b" -->
   Your new architecture can't overfit a tiny handful of training examples. What does that most likely mean?

   - [x] There is a bug
   - [ ] It needs a much bigger dataset
   - [ ] It is perfectly regularized

   <details><summary>Answer</summary>

   A bug. Any working model should be able to memorize a few examples, which makes this a cheap sanity check before an expensive full run.

   </details>

5. <!-- q: open id="f2e09428" -->
   Why start from an existing, well-tested architecture instead of designing one from first principles?

   <details><summary>Answer</summary>

   There is no formula for the right depth and width, and most successful architectures are well-understood building blocks arranged for a data shape. Starting from a tested one and adjusting it is cheaper and safer. Always confirm a simple baseline fails before building something elaborate.

   </details>

## Before moving on
<!-- bite: a16524e5-499c-47f6-81e2-0b8c2c22c558 -->

Once the shape of the model is chosen, the next decision is where its weights start. **Next:** [[machine-learning/12-building-and-fine-tuning/02-training-from-scratch-vs-fine-tuning|Training From Scratch vs. Fine-Tuning]].

## Related
<!-- bite: af0be02e-8568-4cf2-8b81-7e1ea1655d6a -->
- [[machine-learning/01-foundations-of-ml/02-what-is-a-model|what-is-a-model]]
- [[02-training-from-scratch-vs-fine-tuning|training-from-scratch-vs-fine-tuning]]
- [[02-matrices|matrices]]
