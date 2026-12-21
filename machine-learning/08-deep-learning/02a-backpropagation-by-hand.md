---
id: 4adf5091-aa22-4bdf-b331-7acc9b5ea30b
---

# Backpropagation by Hand: One Training Step on a Small Network

**Backpropagation is the method that trains a neural network by passing the output error backwards, layer by layer, to find how much each weight is to blame, then changing each weight to reduce the error.**

## Before you start
<!-- bite: d6bb9459-c09f-4373-9929-5c0ee2e76a82 -->

You should have read [[machine-learning/08-deep-learning/02-neural-network-fundamentals-2|02 — Neural Network Fundamentals 2]]: forward propagation and the idea of backpropagation.

After this lesson you will be able to:

1. run a forward pass through a small network with sigmoid or Gaussian activations, and compute the error;
2. compute the output and hidden deltas and update every weight with a learning rate;
3. explain the learning rate and momentum, and check that the step lowered the error.

## What backpropagation by hand is
<!-- bite: 38b5a85b-132d-493e-a125-9f945bea7982 -->

How does a network know which weight to blame for an error? It works backwards from the output, one layer at a time.

With sigmoid units, $E = \tfrac{1}{2}(t - o)^2$ and learning rate $\eta$:

1. **Forward pass:** for each unit, net $= \sum w x$, then out $= \sigma(\text{net}) = \dfrac{1}{1 + e^{-\text{net}}}$.
2. **Output delta:** $\delta_o = -(t - o)\,o(1 - o)$, where $o(1 - o)$ is the sigmoid's slope.
3. **Hidden deltas:** $\delta_h = \left(\sum_k \delta_k w_{hk}\right) h(1 - h)$, using the **old** output weights.
4. **Gradient of each weight:** $\partial E/\partial w = \delta \times (\text{the input to that weight})$.
5. **Update:** $w \leftarrow w - \eta\,\partial E/\partial w$. Work out every new weight first, then apply them all together.

## The network
<!-- bite: a88ba396-441b-4476-a702-f8a21fd7086b -->

Inputs $I_1 = 1.0$ and $I_2 = 0.5$; target $t = 0.8$; learning rate $\eta = 0.5$; no biases. The weights are:

| From → to | Weight |
|---|---|
| $I_1 \to H_1$ | 0.4 |
| $I_2 \to H_1$ | 0.3 |
| $I_1 \to H_2$ | −0.2 |
| $I_2 \to H_2$ | 0.6 |
| $H_1 \to O$ | 0.5 |
| $H_2 \to O$ | −0.4 |

## Worked example 1: the forward pass
<!-- bite: ae409fa2-fea3-483a-b428-fad82735f698 -->

**Formula.** net $= \sum w x$; out $= 1/(1 + e^{-\text{net}})$; $E = \tfrac{1}{2}(t - o)^2$.

**What we know:** the network above. **What we want:** every unit's net input and output, and the error.

**Put in the values:**

- $H_1$: net $= 0.4(1.0) + 0.3(0.5) = 0.55$, out $= \mathbf{0.6341}$.
- $H_2$: net $= -0.2(1.0) + 0.6(0.5) = 0.10$, out $= \mathbf{0.5250}$.
- $O$: net $= 0.5(0.6341) - 0.4(0.5250) = 0.1071$, out $= \mathbf{0.5267}$.
- $E = \tfrac{1}{2}(0.8 - 0.5267)^2 = \mathbf{0.0373}$.

## Seeing worked example 1
<!-- bite: 9c19ba82-3cc8-4a55-ba73-0a8da3442811 -->

![Worked example 1: the forward pass through a 2-2-1 network; hidden outputs 0.6341 and 0.5250, output 0.5267 against a target of 0.8, error 0.0373.](../images/bp-02a-we1-forward.svg)

## Worked example 2: the output layer
<!-- bite: 4bcdc5e9-a237-4aa6-9b50-3e8e8b8457b1 -->

**Formula.** $\delta_o = -(t - o)\,o(1 - o)$; $w \leftarrow w - \eta\,\delta_o h$.

**What we know:** $o = 0.5267$, $t = 0.8$, $h_1 = 0.6341$, $h_2 = 0.5250$, $\eta = 0.5$. **What we want:** $\delta_o$ and the two new output weights.

**Put in the values:** $\delta_o = -(0.2733)(0.5267)(0.4733) = \mathbf{-0.0681}$.

- $H_1 \to O$: $0.5 - 0.5(-0.0681)(0.6341) = \mathbf{0.5216}$.
- $H_2 \to O$: $-0.4 - 0.5(-0.0681)(0.5250) = \mathbf{-0.3821}$.

The output was too low, so both weights move up, raising the output next time.

## Worked example 3: the hidden layer
<!-- bite: d19191b6-164d-4e9f-87e8-8dda5c8fe189 -->

**Formula.** $\delta_h = \delta_o\,w_{ho}\,h(1 - h)$, with the old $w_{ho}$; then $w \leftarrow w - \eta\,\delta_h I$.

**What we know:** $\delta_o = -0.0681$, old output weights $0.5$ and $-0.4$, $h_1 = 0.6341$, $h_2 = 0.5250$. **What we want:** the hidden deltas and the four new input weights.

**Put in the values:** $\delta_{H_1} = -0.0681(0.5)(0.6341)(0.3659) = \mathbf{-0.00790}$ and $\delta_{H_2} = -0.0681(-0.4)(0.5250)(0.4750) = \mathbf{0.00679}$.

- $I_1 \to H_1$: $0.4 - 0.5(-0.00790)(1.0) = \mathbf{0.4040}$; $I_2 \to H_1$: $\mathbf{0.3020}$.
- $I_1 \to H_2$: $-0.2 - 0.5(0.00679)(1.0) = \mathbf{-0.2034}$; $I_2 \to H_2$: $\mathbf{0.5983}$.

**Check:** with all six new weights, a new forward pass gives $o = 0.5327$ and $E = 0.0357$, lower than 0.0373. The step helped.

## Seeing worked examples 2 and 3
<!-- bite: 07558034-193f-4a2d-bf73-276cb0385249 -->

![Worked examples 2 and 3: every weight after one backpropagation step with learning rate 0.5; the output weights grow and the hidden weights shift slightly.](../images/bp-02a-we3-updated.svg)

## Worked example 4: a Gaussian activation
<!-- bite: 3d09fb39-f40d-4bac-9c0c-6bdabc402f93 -->

**Formula.** The Gaussian activation $f(x) = a\,e^{-(x - b)^2/(2c^2)}$ is a bell centred on $b$, with height $a$ and width $c$.

**What we know:** the hidden net inputs $0.55$ and $0.10$ from worked example 1, with $a = 1$, $b = 0.5$, $c = 1$. **What we want:** the hidden outputs with this activation.

**Put in the values:** $H_1 = e^{-(0.05)^2/2} = \mathbf{0.9988}$ and $H_2 = e^{-(0.40)^2/2} = \mathbf{0.9231}$.

Both are near 1 because both inputs are close to the centre $b = 0.5$. A sigmoid only ever grows with its input; a Gaussian responds most to inputs near one value, as radial basis function networks use.

## Seeing worked example 4
<!-- bite: a91d157e-1ac2-4a22-93a7-d2c6d83e0363 -->

![Worked example 4: the Gaussian activation with a = 1, b = 0.5, c = 1 is a bell peaking at 1 when the net input is 0.5; net input 0.55 gives 0.9988 and 0.10 gives 0.9231, against sigmoid outputs of 0.6341 and 0.5250.](../images/bp-02a-we4-gaussian.svg)

## Worked example 5: momentum
<!-- bite: ac18991b-b699-4c93-ae63-82d88957f858 -->

**Formula.** $\Delta w_{\text{new}} = \beta\,\Delta w_{\text{old}} - \eta\,\partial E/\partial w$, then $w \leftarrow w + \Delta w_{\text{new}}$.

**What we know:** the $H_1 \to O$ weight; its gradient is $\delta_o h_1 = -0.0681 \times 0.6341 = -0.0432$; its previous change was $\Delta w_{\text{old}} = -0.02$; $\beta = 0.9$, $\eta = 0.5$. **What we want:** this step's change.

**Put in the values:** $\Delta w = 0.9(-0.02) - 0.5(-0.0432) = -0.018 + 0.0216 = \mathbf{0.0036}$.

Without momentum the change would be $+0.0216$. The old downward movement damps it, which smooths a zig-zagging descent, like a low-pass filter.

## Your turn: a different target
<!-- bite: 7750f982-14b2-4323-bc4a-6cb43bcef6ac -->

Take the same forward pass, but with target $t = 0.2$. Find $\delta_o$ and the new $H_1 \to O$ weight.

<details><summary>Check</summary>

$\delta_o = -(0.2 - 0.5267)(0.5267)(0.4733) = 0.0815$, so the weight becomes $0.5 - 0.5(0.0815)(0.6341) = 0.4742$. The output was too high, so the weight moves down.

</details>

## The learning rate, and its limits
<!-- bite: 143a07c8-5f28-4d58-b582-788d315a7ce3 -->

1. **Too small** a learning rate: each step is tiny and training is very slow.
2. **Too large**: the steps overshoot, and the error swings or grows.
3. **Local minima:** gradient descent can settle in a dip that isn't the lowest. Momentum helps roll through small dips; restarts, simulated annealing or a genetic algorithm that evolves the weights are other fixes.

## Common pitfalls
<!-- bite: ec4209a0-c6ba-4b8d-a2c2-e5ed5ca25178 -->

1. **Using new output weights in the hidden deltas.** Use the old ones; update everything at the end.
2. **Dropping the minus sign in $\delta_o$.** With $\delta_o = -(t - o)o(1 - o)$, the update is $w - \eta\delta x$.
3. **Multiplying by the wrong input.** Each weight's gradient uses the input on **its own** connection: $I$ for hidden weights, $h$ for output weights.
4. **Using $\sigma(\text{net})(1 - \sigma)$ with the net instead of the output.** The slope is $o(1 - o)$, where $o$ is the output.
5. **Mixing error conventions.** $E = \tfrac{1}{2}(t - o)^2$ and $E = (t - o)^2$ differ by a factor of 2; state which one you use.

## Check your understanding
<!-- bite: 23fadf0a-98ac-462c-be2e-da0e84fe6cba -->

Try each one before you open the answer.

1. <!-- q: exact id="9a4c2e7b-6f1d-4b38-a5e0-3c8b7d2f1e94" answer="0.5" -->
   What is the sigmoid of a net input of 0?

   <details><summary>Answer</summary>

   $0.5$, because $1/(1 + e^0) = 1/2$.

   </details>

2. <!-- q: exact id="4e7b1a9c-2d5f-4c86-b3e1-8f0a6d2c9b57" answer="0.21" -->
   A sigmoid unit outputs $0.7$. What is the slope $o(1 - o)$ there?

   <details><summary>Answer</summary>

   $0.7 \times 0.3 = 0.21$.

   </details>

3. <!-- q: exact id="d1f8c3b6-7a2e-4e59-9c04-5b6e1a8d3f27" answer="-0.096" -->
   An output unit gives $o = 0.6$ against a target of $1$. What is $\delta_o = -(t - o)\,o(1 - o)$?

   <details><summary>Answer</summary>

   $-(0.4)(0.6)(0.4) = -0.096$.

   </details>

4. <!-- q: mcq id="6c3a9e2f-8b4d-4f71-a0e6-2d9c5b1f7a38" -->
   When computing a hidden unit's delta, which output weights do you use?

   - [x] The old weights, from before this step's update
   - [ ] The new weights, already updated
   - [ ] The average of the old and new weights
   - [ ] None: hidden deltas don't use output weights

   <details><summary>Answer</summary>

   The old weights. All gradients come from the same forward pass; the updates are applied together at the end.

   </details>

5. <!-- q: open id="b8e5f2a1-3c7d-4a94-8e26-1f9b4c7d0a53" -->
   Why does momentum help gradient descent?

   <details><summary>Answer</summary>

   It adds a fraction of the previous change to the current one. Steps that keep pointing the same way build up speed, while steps that flip direction partly cancel, so the descent is smoother and can roll through small dips instead of stopping in them.

   </details>

## Before moving on
<!-- bite: 2bec6bf4-b11e-4c55-9b04-da9e8a14d18e -->

You can do a forward pass, compute the deltas, update every weight and check that the error fell. **Next:** [[machine-learning/08-deep-learning/03-training-loop-in-pytorch|03 — Training Loop in PyTorch]], where code does the same steps.

## Related
<!-- bite: 023cd628-6ba2-49ac-9e41-31a7898bb633 -->

- Previous: [[machine-learning/08-deep-learning/02-neural-network-fundamentals-2|02 — Neural Network Fundamentals 2]].
- [[bio-inspired-computing/03-biological-neural-networks|Biological Neural Networks]]: the real neurons these units copy.
- [[machine-learning/08-deep-learning/index|Deep learning]]

## About this lesson
<!-- bite: b9dd1d12-9a87-4703-a11d-ce15ed93eb61 -->

**Level:** Intermediate. **Covers:** the forward pass, output and hidden deltas, weight updates, the Gaussian activation, the learning rate, momentum and local minima.

**Where it sits:** optional lesson 02a, after [[machine-learning/08-deep-learning/02-neural-network-fundamentals-2|02]]; the main sequence continues at 03.

**Source:** the author's SSG 438 study notes on artificial neural networks (the backpropagation recipe, the Gaussian activation and momentum). The worked examples use fresh numbers. Every number is asserted in `scripts/diagrams/bio_inspired_ssg438.py`, which also draws the pictures.
