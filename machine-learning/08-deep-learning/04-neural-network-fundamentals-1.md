---
id: d5e0f6c0-ce55-478d-b4ce-9e1ca2c82d4c
---

# Neural Network Fundamentals 1: Neurons, Layers and Activations

**A neural network is a model made of many small units, called neurons, connected in layers, where each unit does a simple sum and passes the result on.**

## Before you start
<!-- bite: 1c883f64-5c42-454b-907a-0e8d7ae6ca87 -->

You should know how one neuron works and why XOR needs more than one ([[machine-learning/08-deep-learning/03-the-perceptron-3|The Perceptron 3]]), and the dot product ([[machine-learning/07-linear-algebra-calculus-and-optimisation/01-linear-algebra/03-dot-product|The Dot Product]]).

After this lesson you will be able to:

- say what a neuron, a layer and an MLP are;
- count the weights and biases in a dense network;
- compute a neuron's output with ReLU or sigmoid;
- explain why the layers need a non-linear activation between them.

## What a neural network is
<!-- bite: 47b42c83-d88b-4769-892e-38f90b2962b2 -->

Stacked together, these simple steps can learn very complex patterns. Neural networks are behind voice assistants, photo filters on your phone and chat apps like ChatGPT.

Next: a quick look back at one neuron, the perceptron.

## The perceptron — one neuron
<!-- bite: 8d119349-dc14-4686-86cb-8448ed0c41d5 -->

Remember the perceptron from the last three lessons? It is the building block here too: a neuron takes inputs, multiplies each by a weight, sums them, adds a bias (written $b$ here, $w_0$ before), and passes the result through an **activation function**. The perceptron's activation was "1 if above 0, else 0"; other neurons use smoother ones:

```text
output = activation( w₁x₁ + w₂x₂ + … + b )
```

That weighted sum is a [[machine-learning/07-linear-algebra-calculus-and-optimisation/01-linear-algebra/03-dot-product|dot product]] — the same operation everywhere in ML. A single perceptron is just a linear classifier (it can only draw a straight boundary); it can't learn XOR, as [[machine-learning/08-deep-learning/03-the-perceptron-3|The Perceptron 3]] proved. The fix is stacking neurons into layers.

## The multi-layer perceptron (MLP)
<!-- bite: b5d9689d-f4c3-4e7f-8e92-7d9fea8583b3 -->

Stack neurons into **layers** — an input layer, one or more **hidden layers**, and an output layer — with every neuron in one layer connected to every neuron in the next. This is a **fully-connected** (dense) network, and with enough hidden units it's a _universal approximator_: it can represent essentially any function. "Deep" learning just means many layers, letting the network learn increasingly abstract features (early layers: edges/simple patterns; later layers: complex concepts).

## Seeing an MLP
<!-- bite: d632de8a-c5d6-4aeb-a4ed-61063ba9e6d5 -->

Three inputs, two hidden layers and two outputs. Every neuron connects to every neuron in the next layer, and every line is one weight to learn.

![A neural network diagram: 3 input neurons, two hidden layers of 4 neurons and 2 output neurons, with every neuron connected to every neuron in the next layer.](../images/mlp-layers.svg)

## Worked example 1: counting a network's parameters
<!-- bite: 6581e0c0-d269-42a4-ba16-f8926e92952a -->

The network in the picture above has layers of 3, 4, 4 and 2 neurons. Every line is one weight, and every neuron after the input layer has one bias.

**Weights**, layer by layer: $3 \times 4 = 12$, $4 \times 4 = 16$ and $4 \times 2 = 8$. Total $12 + 16 + 8 = 36$.

**Biases:** $4 + 4 + 2 = 10$.

**Parameters:** $36 + 10 = 46$ numbers for training to learn.

In general, a dense layer from $m$ neurons to $n$ neurons has $m \times n + n$ parameters. The PyTorch model in [[machine-learning/08-deep-learning/07-training-loop-in-pytorch|The Training Loop in PyTorch]] has layers of 10, 32 and 1: $10 \times 32 + 32 = 352$ and $32 \times 1 + 1 = 33$, so 385.

## Seeing example 1
<!-- bite: c6c58f49-fa22-4267-b9bb-86dfe0fc8892 -->

The count for each gap between layers sits above it.

![A 3-4-4-2 network. Between layers there are 3 × 4 = 12, 4 × 4 = 16 and 4 × 2 = 8 weights, plus 4, 4 and 2 biases: 46 parameters.](../images/dl-ex4-parameters.svg)

## Activation functions — where non-linearity comes from
<!-- bite: 69412ac7-5645-492c-a5ca-530804e3c1e8 -->

Without a non-linear activation between layers, stacking layers is pointless — a chain of linear operations collapses into a single linear one. Activations are what let networks learn non-linear patterns:

| Function               | Shape                                 | Use                                                                          |
| ---------------------- | ------------------------------------- | ---------------------------------------------------------------------------- |
| **ReLU** (`max(0, x)`) | 0 for negatives, linear for positives | the default hidden-layer activation — cheap, avoids vanishing gradients      |
| **Sigmoid**            | squashes to (0, 1)                    | binary output as a probability; avoid in hidden layers (vanishing gradients) |
| **Softmax**            | vector → probability distribution     | multi-class output layer                                                     |
| **Tanh**               | squashes to (−1, 1)                   | sometimes in RNNs                                                            |

ReLU's dominance in hidden layers is a big part of why deep networks became trainable — it doesn't saturate for positive values, so gradients flow.

As formulas, for a neuron's weighted sum $z$:

$$
\text{ReLU}(z) = \max(0, z) \qquad \sigma(z) = \frac{1}{1 + e^{-z}}
$$

Softmax takes one score $z_i$ per class and turns the scores into probabilities that add to 1: $p_i = \frac{e^{z_i}}{\sum_j e^{z_j}}$.

## Seeing the activation functions
<!-- bite: 6f519304-6386-4ad2-94a9-ed23e309b897 -->

The three shapes side by side. ReLU is flat for negatives and a straight line for positives. Sigmoid and tanh are S-shaped, and flatten out at the ends, which is where gradients vanish.

![Three activation function plots: ReLU flat at zero then rising straight; sigmoid an S curve from 0 to 1; tanh an S curve from minus 1 to 1.](../images/activation-functions.svg)

## Worked example 2: one neuron, two activations
<!-- bite: 30b48c79-1107-4cae-8d0b-7745a5f2fa78 -->

Inputs $x = (2, -1, 3)$, weights $w = (0.5, 2, -1)$ and bias $b = 1$.

**Step 1: the weighted sum.**

$$
z = 2 \times 0.5 + (-1) \times 2 + 3 \times (-1) + 1 = 1 - 2 - 3 + 1 = -3
$$

**Step 2: the activation.**

- ReLU: $\max(0, -3) = 0$. The neuron passes nothing on.
- Sigmoid: $\sigma(-3) = \frac{1}{1 + e^{3}} = \frac{1}{1 + 20.09} \approx 0.047$. Small, but not zero.

The same sum gives different outputs: the activation decides what the neuron passes on.

## Seeing example 2
<!-- bite: fd38c55c-2c11-4f8b-9fd6-4db2e5c7520d -->

Three inputs, three weights, one sum and two possible outputs.

![Inputs 2, −1 and 3 with weights 0.5, 2 and −1 and bias 1 give z = −3. ReLU(−3) = 0 and sigmoid(−3) ≈ 0.047.](../images/dl-ex1-neuron.svg)

## Check your understanding
<!-- bite: 82b4da7c-bf64-4774-9aca-4a62c6c58fcd -->

Try each one before you open the answer.

1. <!-- q: exact id="d6cbebd7" answer="5" accept="five" -->
   A neuron has weights w₁ = 2 and w₂ = 1, bias b = −1, and ReLU activation. The inputs are x₁ = 1 and x₂ = 4. What is its output?

   <details><summary>Answer</summary>

   5. The weighted sum is 2×1 + 1×4 − 1 = 5, and ReLU(5) = max(0, 5) = 5.

   </details>

2. <!-- q: mcq id="682b0796" -->
   Which activation goes on the output layer of a classifier with many classes?

   - [ ] ReLU
   - [ ] Sigmoid
   - [x] Softmax
   - [ ] Tanh

   <details><summary>Answer</summary>

   Softmax, which turns the outputs into a probability distribution. ReLU is the default for hidden layers, and sigmoid is for a single binary output.

   </details>

3. <!-- q: mcq id="e810ed38" -->
   What can a single perceptron not learn?

   - [ ] AND
   - [ ] OR
   - [x] XOR

   <details><summary>Answer</summary>

   XOR. A single perceptron is a linear classifier and can only draw a straight boundary, and XOR needs more than one. Stacking neurons into layers fixes it.

   </details>

4. <!-- q: open id="dc7d1da9" -->
   Why is it pointless to stack layers without a non-linear activation between them?

   <details><summary>Answer</summary>

   A chain of linear operations collapses into a single linear operation, so the extra layers add nothing. The non-linear activations are what let the network learn non-linear patterns.

   </details>

## Check your understanding: worked problems
<!-- bite: 179fa9bc-d08b-4436-af20-dc17475972bd -->

Work each one out on paper first, then type your answer.

1. <!-- q: exact id="585cb23c" answer="0.5" accept="1/2" -->
   A neuron has weights 1 and 1, bias −2 and a sigmoid activation. The inputs are 1 and 1. What is its output?

   <details><summary>Answer</summary>

   0.5. The weighted sum is $1 + 1 - 2 = 0$, and $\sigma(0) = \frac{1}{1 + e^{0}} = \frac{1}{2}$.

   </details>

2. <!-- q: exact id="7d946297" answer="43" -->
   A dense network has layers of 4, 5 and 3 neurons. How many parameters (weights and biases) does it have?

   <details><summary>Answer</summary>

   43. From 4 to 5: $4 \times 5 + 5 = 25$. From 5 to 3: $5 \times 3 + 3 = 18$. Total $25 + 18 = 43$.

   </details>

## Before moving on
<!-- bite: cdb4e5ee-8637-4d1a-b94a-069e21273d4a -->

A neuron multiplies its inputs by weights, adds a bias, and passes the sum through an activation. Layers of neurons make an MLP, a dense layer from $m$ neurons to $n$ has $m \times n + n$ parameters, and the non-linear activations between layers are what let a network learn curved patterns.

**Next:** [[machine-learning/08-deep-learning/05-neural-network-fundamentals-2|Neural Network Fundamentals 2]]. You know what one neuron does. Next: running data through a whole network, scoring its answer, and learning from the mistake.

## About this lesson
<!-- bite: fefb238d-c553-42b6-b689-9d9930d49ef6 -->

**Level:** reference. **Covers:** from the roadmap.sh `machine-learning` roadmap. A recap of the perceptron, layers and the MLP, and activation functions, with two worked examples (counting parameters, and one neuron with two activations). Part 1 of 2 on neural network fundamentals. The worked examples and checks were added. The worked examples' numbers are asserted by `scripts/diagrams/ml_dl_examples.py`. Split from the longer lesson on 2026-12-04, so each part fits one sitting.
