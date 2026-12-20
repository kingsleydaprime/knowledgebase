---
id: 39ab129f-2e08-42f2-b02b-a8c189b6ac87
---

# Neural Network Fundamentals 2: Forward Pass, Loss and Backpropagation

**A network learns by running data forward, measuring its mistake, and passing the blame backwards.**

## Before you start
<!-- bite: 4f2fd882-3b57-40ca-8d32-f00e91573fcc -->

Read [[machine-learning/08-deep-learning/01-neural-network-fundamentals-1|Neural Network Fundamentals 1]] first. You also need the chain rule ([[machine-learning/07-linear-algebra-calculus-and-optimisation/02-calculus/03-chain-rule|The Chain Rule]]), log loss ([[machine-learning/05-model-evaluation/03-evaluation-metrics-3|Evaluation Metrics 3]]) and MSE ([[machine-learning/05-model-evaluation/05-evaluation-metrics-5|Evaluation Metrics 5]]).

After this lesson you will be able to:

- run a forward pass through a small network by hand, and score it;
- turn scores into probabilities with softmax, and compute the cross-entropy;
- say what backpropagation does and how training repeats it;
- name the key training settings: epochs, batches and the learning rate.

## What training a network is
<!-- bite: 7daac716-60c1-43c6-8261-c088f8066df1 -->

Neural Network Fundamentals 1 built the network. Training it is a loop: feed an input forward to get a prediction, measure how wrong it is with a loss, then work backwards to find how each weight should change.

Next: the forward pass.

## Forward propagation
<!-- bite: ee0d25b8-502f-4313-b218-b3cf81098296 -->

**Forward pass**: feed the input through the layers — each layer computes its weighted sums and activations — until the output layer produces a prediction. Then a **loss function** measures how wrong that prediction is versus the true answer:

| Loss              | For                                         |
| ----------------- | ------------------------------------------- |
| **Cross-entropy** | classification (pairs with softmax/sigmoid) |
| **MSE**           | regression                                  |

Cross-entropy is the log loss from [[machine-learning/05-model-evaluation/03-evaluation-metrics-3|Evaluation Metrics 3]]: $-\ln$ of the probability the network gave the true class.

## Worked example 1: a forward pass by hand
<!-- bite: 2416ea0f-5a58-439d-b4fb-488a570c0e63 -->

A network with 2 inputs, 2 hidden ReLU neurons, and 1 output neuron with no activation. The inputs are $x_1 = 1$ and $x_2 = 2$.

| Neuron | Weights | Bias |
| --- | --- | --- |
| Hidden 1 | 1 from $x_1$, −1 from $x_2$ | 0.5 |
| Hidden 2 | 0.5 from $x_1$, 1 from $x_2$ | 0 |
| Output | 2 from hidden 1, 0.4 from hidden 2 | −0.2 |

**Step 1: the hidden layer.**

- Hidden 1: $1 \times 1 + (-1) \times 2 + 0.5 = -0.5$, and ReLU gives 0.
- Hidden 2: $0.5 \times 1 + 1 \times 2 + 0 = 2.5$, and ReLU gives 2.5.

**Step 2: the output.** $\hat{y} = 2 \times 0 + 0.4 \times 2.5 - 0.2 = 0.8$.

**Step 3: the loss.** The true answer is 1, so the squared error is $(0.8 - 1)^2 = 0.04$.

Hidden 1 passed on 0, so for this input its weights have no effect on the output at all.

## Seeing example 1
<!-- bite: e0c84072-c54c-401b-b21b-04f981c785e5 -->

Values flow left to right, one layer at a time.

![Inputs 1 and 2 feed two hidden ReLU neurons with sums −0.5 and 2.5, giving 0 and 2.5. The output is 2 × 0 + 0.4 × 2.5 − 0.2 = 0.8, and against a target of 1 the loss is 0.04.](../images/dl-ex2-forward-pass.svg)

## Worked example 2: softmax and cross-entropy
<!-- bite: 61741f94-217d-4fd8-9908-51804b01a250 -->

A classifier's output layer gives scores 2, 1 and 0.1 for cat, dog and bird. The picture really is a cat.

**Step 1: $e$ to each score.** $e^{2} \approx 7.389$, $e^{1} \approx 2.718$ and $e^{0.1} \approx 1.105$. Total $\approx 11.213$.

**Step 2: divide by the total.** Cat $\frac{7.389}{11.213} \approx 0.659$, dog $\approx 0.242$ and bird $\approx 0.099$. They add to 1.

**Step 3: cross-entropy.** $-\ln 0.659 \approx 0.417$.

Had cat's probability been 0.99, the loss would be $-\ln 0.99 \approx 0.010$; had it been 0.1, the loss would be $-\ln 0.1 \approx 2.303$. Training pushes the true class's score up.

## Seeing example 2
<!-- bite: 0d9868f4-d0a3-417b-af34-408f103918ee -->

The green bar is the true class. Only its probability enters the loss.

![Scores 2, 1 and 0.1 become e-powers 7.389, 2.718 and 1.105, total 11.213, and probabilities 0.659, 0.242 and 0.099. The true class is cat, so the cross-entropy is −ln 0.659 ≈ 0.417.](../images/dl-ex3-softmax.svg)

## Backpropagation — how it learns
<!-- bite: 29092880-8ff3-41b9-aa4b-8c47981ddb18 -->

The core algorithm of deep learning. After the forward pass computes the loss, **backpropagation** works _backward_ through the network computing the gradient of the loss with respect to every weight — how much each weight contributed to the error — by applying the [[machine-learning/07-linear-algebra-calculus-and-optimisation/02-calculus/03-chain-rule|chain rule]] of calculus layer by layer. Then an **optimizer** (gradient descent and its variants — [[machine-learning/07-linear-algebra-calculus-and-optimisation/03-optimization|optimization]]) nudges each weight in the direction that reduces the loss.

```text
forward pass → compute loss → backpropagate (chain rule → gradients) → optimizer updates weights → repeat
```

That loop, run over many batches for many epochs, _is_ training. Everything fancier — CNNs, transformers — is this same forward/backward/update loop with different layer types. Seeing it as real code is the whole point of the [[machine-learning/08-deep-learning/03-training-loop-in-pytorch|PyTorch training loop]] note.

## Key training concepts
<!-- bite: 5f3949cf-76f3-485a-93c4-614875ec025a -->

- **Epoch** — one full pass over the training data; **batch** — the subset processed before each weight update ([[machine-learning/07-linear-algebra-calculus-and-optimisation/03-optimization|batches]]).
- **Learning rate** — how big each update step is; the single most important hyperparameter. Too high diverges, too low crawls.
- **Vanishing/exploding gradients** — in deep networks, gradients can shrink to nothing or blow up as they propagate back; ReLU, careful initialization, batch normalization, and residual connections are the fixes that made very deep networks trainable.
- **Regularization for nets** — dropout (randomly zeroing neurons during training) and weight decay (L2) fight [[machine-learning/05-model-evaluation/07-overfitting-and-regularization-2|overfitting]], the same battle as everywhere.

## When to reach for deep learning
<!-- bite: 1a5b3478-43bc-4a8a-be21-382a975c9b08 -->

Neural nets earn their cost on **unstructured data** — images ([[machine-learning/09-computer-vision/index|CNNs]]), text/sequences ([[machine-learning/10-sequence-models-and-nlp/index|transformers]]), audio — and huge datasets. On structured/tabular data, [[machine-learning/06-classical-ml/16-decision-trees-8|gradient boosting]] usually wins for less cost. Match the tool to the data shape.

## Check your understanding
<!-- bite: 60e4d463-6f87-45cf-8ecd-19b906607725 -->

Try each one before you open the answer.

1. <!-- q: gap id="4ee1c252" answers="cross-entropy|cross entropy;mse|mean squared error" -->
   Fill in the gaps. For classification, the usual loss is ___. For regression, it is ___.

   <details><summary>Answer</summary>

   Cross-entropy for classification (it pairs with softmax or sigmoid), and MSE for regression.

   </details>

2. <!-- q: mcq id="ed7ad2e1" -->
   What does backpropagation work out?

   - [x] The gradient of the loss for every weight
   - [ ] The network's prediction for an input
   - [ ] The best learning rate

   <details><summary>Answer</summary>

   The gradient of the loss with respect to every weight: how much each weight added to the error. The forward pass makes the prediction, and the optimizer then uses the gradients to update the weights.

   </details>

3. <!-- q: gap id="8f9d7756" answers="epoch" -->
   Fill in the gap. One full pass over all the training data is called an ___.

   <details><summary>Answer</summary>

   An epoch. A batch is the smaller chunk processed before each weight update.

   </details>

## Check your understanding: worked problems
<!-- bite: 5dfbf812-8950-42a1-b18f-9dd12d29ccf1 -->

Work each one out on paper first, then type your answer.

1. <!-- q: exact id="4cb2e2e7" answer="7" accept="seven" -->
   A hidden layer has two ReLU neurons, with weighted sums −1 and 3. The output neuron computes $0.5 h_1 + 2 h_2 + 1$, with no activation. What is the output?

   <details><summary>Answer</summary>

   7. ReLU turns −1 into 0 and keeps 3, so the output is $0.5 \times 0 + 2 \times 3 + 1 = 7$.

   </details>

2. <!-- q: gap id="7a5944aa" answers="0.25|1/4;1.38629436112" sigfigs="3" -->
   Fill in the gaps. A 4-class network gives the scores 1, 1, 1 and 1. After softmax, each class's probability is ___, and the cross-entropy for the true class is ___.

   <details><summary>Answer</summary>

   0.25 and about 1.386. Equal scores give equal probabilities, $\frac{1}{4}$ each, and the loss is $-\ln 0.25 = \ln 4 \approx 1.386$.

   </details>

## Before moving on
<!-- bite: 8c5bfbee-d5ad-4e05-a45e-ec8d9ac9ffe6 -->

Training is a forward pass, a loss, backpropagation and an update, repeated over many batches and epochs. Softmax turns the output scores into probabilities, and cross-entropy punishes a low probability on the true class.

**Next:** [[machine-learning/08-deep-learning/03-training-loop-in-pytorch|The Training Loop in PyTorch]]. You know how a network learns on paper. Next: the same steps as real code.

**Optional detour:** [[machine-learning/08-deep-learning/02a-backpropagation-by-hand|02a — Optional: Backpropagation by Hand]] does one full backpropagation step with numbers.

## Related
<!-- bite: bd074feb-df4c-4e1f-b0b7-a2057f84d4db -->

- [[machine-learning/08-deep-learning/03-training-loop-in-pytorch|Training Loop in PyTorch]] — this as runnable code
- [[machine-learning/07-linear-algebra-calculus-and-optimisation/02-calculus/03-chain-rule|Chain Rule]] — the calculus backprop is built on
- [[machine-learning/07-linear-algebra-calculus-and-optimisation/03-optimization|Optimization]] — the gradient descent that updates weights

## About this lesson
<!-- bite: 953b394c-a1d1-49aa-92fe-9cca013239e5 -->

**Level:** reference. **Covers:** from the roadmap.sh `machine-learning` roadmap. Forward propagation, loss functions, backpropagation, the key training concepts and when to use deep learning, with two worked examples (a forward pass by hand, and softmax with cross-entropy). Part 2 of 2 on neural network fundamentals. The worked examples and checks were added. The worked examples' numbers are asserted by `scripts/diagrams/ml_dl_examples.py`. Split from the longer lesson on 2026-12-04, so each part fits one sitting.
