---
id: 97b942fd-5ea6-4b09-9c04-d0f45e2c5c88
---

# The Training Loop in PyTorch

**The training loop is gradient descent written as real PyTorch code.**

## Before you start
<!-- bite: f2d26d85-6031-47ca-b2b6-81563eb461aa -->

Read [[machine-learning/08-deep-learning/02-neural-network-fundamentals-2|Neural Network Fundamentals 2]] first. You need derivatives and gradient descent ([[machine-learning/07-linear-algebra-calculus-and-optimisation/02-calculus/01-derivatives|Derivatives]] and [[machine-learning/07-linear-algebra-calculus-and-optimisation/03-optimization|Optimization]]).

After this lesson you will be able to:

- name the pieces of a PyTorch training loop and what each line does;
- take a gradient-descent step by hand;
- spot a learning rate that is too high;
- explain what forgetting `zero_grad()` does to the weights;
- work out the steps per epoch.

## What the training loop is
<!-- bite: 2a66b26e-fa0e-4bb2-a252-451330d4ac95 -->

[[machine-learning/07-linear-algebra-calculus-and-optimisation/03-optimization|Optimization]] describes gradient descent conceptually; this note is the same loop, in actual code. PyTorch is the most widely used deep learning framework for exactly this — it handles automatic differentiation (see [[03-chain-rule|chain-rule]]) so you write the forward pass and let the framework work out the gradients.

Next: the pieces of the loop, then the loop itself.

## The pieces
<!-- bite: 89880219-98cb-439d-a6f1-1324e87b5ff9 -->

```python
import torch
import torch.nn as nn

# 1. the model — a stack of layers (matrix multiplications + nonlinearities, see matrix-multiplication.md)
model = nn.Sequential(
    nn.Linear(10, 32),
    nn.ReLU(),
    nn.Linear(32, 1),
)

# 2. the loss function — what "wrong" means (see probability-and-statistics for why cross-entropy looks the way it does)
loss_fn = nn.MSELoss()

# 3. the optimizer — the update rule applied to the gradient (see optimization.md's "optimizer variants")
optimizer = torch.optim.Adam(model.parameters(), lr=0.001)
```

## The loop itself
<!-- bite: fc8bbd08-b6ae-4fc4-bf7a-79e394d99281 -->

```python
for epoch in range(num_epochs):
    for batch_inputs, batch_targets in dataloader:
        optimizer.zero_grad()                  # clear gradients from the previous step
        predictions = model(batch_inputs)       # forward pass
        loss = loss_fn(predictions, batch_targets)
        loss.backward()                          # backward pass — autodiff computes all gradients
        optimizer.step()                         # apply the update: params -= lr * gradient (Adam's version of this)
```

Each of these four lines inside the batch loop maps directly onto a step of gradient descent from [[machine-learning/07-linear-algebra-calculus-and-optimisation/03-optimization|optimization]]: compute predictions, measure the loss, compute gradients, apply the update. Nothing here is conceptually new — this is that exact loop, expressed in a framework that handles the derivative computation for you.

## Worked example 1: one gradient-descent step by hand
<!-- bite: a606225c-3eb7-4ef8-8a9a-4e76b2d67335 -->

A model with one weight predicts $\hat{y} = w x$. There is one training example, $x = 2$ and $y = 6$. Start at $w = 1$, with plain gradient descent (`torch.optim.SGD`) and learning rate 0.05.

**Step 1: forward pass and loss.** $\hat{y} = 1 \times 2 = 2$, so the loss is $L = (\hat{y} - y)^2 = (2 - 6)^2 = 16$.

**Step 2: gradient.** By the chain rule, $\frac{dL}{dw} = 2(wx - y) \times x = 2 \times (2 - 6) \times 2 = -16$.

**Step 3: update.** $w \leftarrow 1 - 0.05 \times (-16) = 1 + 0.8 = 1.8$.

The new loss is $(1.8 \times 2 - 6)^2 = (-2.4)^2 = 5.76$, down from 16. One more step: the gradient is $2 \times (3.6 - 6) \times 2 = -9.6$, so $w = 1.8 + 0.48 = 2.28$ and the loss is about 2.07. The best weight is $w = 3$, because $3 \times 2 = 6$.

Step 2 is what `loss.backward()` does, and Step 3 is what `optimizer.step()` does, for every weight at once.

## Seeing example 1
<!-- bite: 9b6051f2-d573-422e-8a81-c5259f030c2b -->

Each step slides down the loss curve towards its bottom at $w = 3$.

![The loss (2w − 6)² against w. From w = 1 (loss 16) the steps go to w = 1.8 (loss 5.76) and w = 2.28 (loss 2.07).](../images/tl-ex2-gd-step.svg)

## Worked example 2: a learning rate that is too high
<!-- bite: a67b6c26-5519-439e-9928-2d385dae7e88 -->

The same model and example, $\hat{y} = wx$ with $x = 2$ and $y = 6$, starting at $w = 1$, but with learning rate 0.3.

- Step 1: the gradient is −16, so $w = 1 - 0.3 \times (-16) = 5.8$. Loss $(11.6 - 6)^2 = 31.36$.
- Step 2: the gradient is $2 \times (11.6 - 6) \times 2 = 22.4$, so $w = 5.8 - 0.3 \times 22.4 = -0.92$. Loss $(-1.84 - 6)^2 \approx 61.47$.

The loss went 16, 31.36, 61.47. Each step jumps right over the minimum at $w = 3$ and lands further away. For this loss, the gap to 3 is multiplied by $1 - 8 \times \text{learning rate}$ at every step: by 0.6 for a rate of 0.05, so it shrinks, and by −1.4 for 0.3, so it grows and flips side. Any rate above 0.25 diverges. If the loss climbs or becomes `NaN`, lower the learning rate first.

## Seeing example 2
<!-- bite: 1bdf6dba-de6e-470f-8276-dd9b6a50a54f -->

Too big a step overshoots the bottom, and each overshoot is bigger than the last.

![The same loss curve. With learning rate 0.3, w goes from 1 (loss 16) to 5.8 (loss 31.36) to −0.92 (loss 61.47), bouncing further from the minimum at 3.](../images/tl-ex3-lr-too-high.svg)

## Why `optimizer.zero_grad()` is easy to forget and breaks everything
<!-- bite: b35e5b1e-e05b-4343-8cf0-b93e2ba399f1 -->

PyTorch **accumulates** gradients by default rather than overwriting them on each `.backward()` call (useful for some advanced techniques, but not what you want in the basic loop). Skipping `zero_grad()` means each batch's gradient gets added on top of the previous batch's, silently corrupting training — a loss that behaves strangely or refuses to improve is a common symptom of this exact mistake.

## Worked example 3: what forgetting zero_grad does
<!-- bite: b45b6c33-b41a-4f54-955a-7a851e2f90da -->

One weight starts at $w = 2$, with learning rate 0.1. Suppose three batches give the gradients 0.4, 0.6 and 0.5.

**With `zero_grad()`**, each step uses only its own batch's gradient:

- $2 - 0.1 \times 0.4 = 1.96$
- $1.96 - 0.1 \times 0.6 = 1.90$
- $1.90 - 0.1 \times 0.5 = 1.85$

**Without it**, the gradients pile up: 0.4, then $0.4 + 0.6 = 1.0$, then $1.0 + 0.5 = 1.5$:

- $2 - 0.1 \times 0.4 = 1.96$
- $1.96 - 0.1 \times 1.0 = 1.86$
- $1.86 - 0.1 \times 1.5 = 1.71$

After three steps the weight has moved 0.29 instead of 0.15, and the gap grows with every batch, because old batches keep pushing.

## Seeing example 3
<!-- bite: 13d2780b-eb65-4291-9af7-82692785cb6a -->

The two paths agree for one step, then split further apart with every batch.

![Starting at w = 2 with learning rate 0.1 and batch gradients 0.4, 0.6, 0.5: with zero_grad the weight goes 1.96, 1.90, 1.85; without it, 1.96, 1.86, 1.71.](../images/tl-ex4-zero-grad.svg)

## Epochs vs batches vs steps
<!-- bite: 2776849d-a200-4eb6-900f-7f32c147d11d -->

- **Batch** — one chunk of training data processed in a single forward/backward pass (see [[machine-learning/07-linear-algebra-calculus-and-optimisation/03-optimization|optimization]] for why training uses mini-batches rather than the whole dataset at once).
- **Epoch** — one full pass through the entire training dataset (every batch, once).
- **Step** — one single update to the parameters (one batch processed).

A dataset of 10,000 examples with a batch size of 100 means 100 steps per epoch — these numbers matter for both estimating training time and for setting learning rate schedules that change over the course of training.

## Worked example 4: steps when the batch size doesn't divide evenly
<!-- bite: 0866f8e2-a117-4d3a-afca-3b4ea9807364 -->

10,000 examples, batch size 64, 20 epochs.

**Step 1: batches per epoch.** $10000 \div 64 = 156$ remainder 16. That is 156 full batches of 64 ($156 \times 64 = 9984$) and one last batch of 16.

**Step 2: steps per epoch.** One update per batch: $156 + 1 = 157$.

**Step 3: total steps.** $157 \times 20 = 3140$.

PyTorch's `DataLoader` keeps the short last batch unless you pass `drop_last=True`. With it, there are 156 steps per epoch, and those 16 examples sit out that epoch.

## Seeing example 4
<!-- bite: 3e0b53a0-5d14-4421-a9ac-18bfe14583ff -->

Many full batches, then one short one.

![10,000 examples in batches of 64: 156 full batches and a last batch of 16, so 157 steps per epoch and 3,140 steps over 20 epochs.](../images/tl-ex1-steps.svg)

## Moving to a GPU
<!-- bite: f1b004f7-5eda-48b0-9904-78071b8e77db -->

```python
device = "cuda" if torch.cuda.is_available() else "cpu"
model = model.to(device)
batch_inputs, batch_targets = batch_inputs.to(device), batch_targets.to(device)
```

Both the model's parameters and every tensor involved in a computation need to be on the same device (CPU or GPU) — a mismatch here (some tensors on GPU, others still on CPU) is one of the most common early errors when first running training on a GPU.

## Gotchas
<!-- bite: 752009a7-39ff-4f1d-a0e4-136c73a4b8da -->

- Forgetting `model.eval()` before evaluation and `model.train()` before resuming training changes behavior for certain layers (dropout, batch normalization) that behave differently between training and inference — a model evaluated without switching to `eval()` mode can give misleading validation numbers.
- A loss that becomes `NaN` partway through training is very often a learning-rate-too-high problem (see [[machine-learning/07-linear-algebra-calculus-and-optimisation/03-optimization|optimization]]) — lowering the learning rate is the first thing to try before suspecting the model architecture or data.
- Not wrapping evaluation code in `torch.no_grad()` wastes memory and time computing gradients that will never be used, since no training happens during evaluation.

## Check your understanding
<!-- bite: c6f81314-3d59-48f6-8883-59f901fef099 -->

Try each one before you open the answer.

1. <!-- q: exact id="0bc68005" answer="100" accept="one hundred" -->
   A dataset has 10,000 examples and the batch size is 100. How many steps are in one epoch?

   <details><summary>Answer</summary>

   100. 10,000 ÷ 100 = 100 batches, and each batch is one step.

   </details>

2. <!-- q: mcq id="0c7ac88d" -->
   What happens if you leave out `optimizer.zero_grad()`?

   - [ ] Nothing, PyTorch clears the gradients itself
   - [x] Each batch's gradient is added on top of the last, which silently corrupts training
   - [ ] The program crashes straight away

   <details><summary>Answer</summary>

   PyTorch accumulates gradients by default, so they pile up across batches. A loss that behaves strangely or refuses to improve is a common symptom.

   </details>

3. <!-- q: gap id="eb3d4994" answers="backward;step" -->
   Fill in the gaps. Inside the loop, `loss.___()` computes all the gradients, and `optimizer.___()` applies the update to the parameters.

   <details><summary>Answer</summary>

   `backward`, then `step`. The full order is: zero_grad, forward pass, loss, backward, step.

   </details>

4. <!-- q: mcq id="792c6c34" -->
   Before evaluating, what should you do? Choose all that apply.

   - [x] Call `model.eval()`
   - [x] Wrap the evaluation in `torch.no_grad()`
   - [ ] Call `loss.backward()`

   <details><summary>Answer</summary>

   `model.eval()` switches dropout and batch norm to inference behaviour, and `torch.no_grad()` stops PyTorch wasting memory on gradients you won't use.

   </details>

5. <!-- q: open id="18f66c75" -->
   You move the model to the GPU but get an error on the first batch. What is a likely cause?

   <details><summary>Answer</summary>

   The batch tensors are still on the CPU. The model's parameters and every tensor in the computation must be on the same device, so move the inputs and targets with `.to(device)` too.

   </details>

## Check your understanding: worked problems
<!-- bite: 56384564-5480-4ed5-9f86-6b310c6ffbff -->

Work each one out on paper first, then type your answer.

1. <!-- q: exact id="64015f7b" answer="32" -->
   A dataset has 1,000 examples and the batch size is 32. The `DataLoader` keeps the last short batch. How many steps are there per epoch?

   <details><summary>Answer</summary>

   32. $1000 \div 32 = 31$ remainder 8, so there are 31 full batches and one batch of 8.

   </details>

2. <!-- q: exact id="3d5e7795" answer="2.4" -->
   A model predicts $\hat{y} = wx$ with loss $(wx - y)^2$. For one example $x = 1$, $y = 4$, the weight is $w = 2$ and the learning rate is 0.1. What is $w$ after one gradient-descent step?

   <details><summary>Answer</summary>

   2.4. The gradient is $2(wx - y)x = 2 \times (2 - 4) \times 1 = -4$, so $w = 2 - 0.1 \times (-4) = 2.4$.

   </details>

3. <!-- q: exact id="2bb8477e" answer="0.65" -->
   A weight starts at 1 with learning rate 0.5. Two batches give the gradients 0.2 and 0.3, and the loop forgets `zero_grad()`. What is the weight after the second step?

   <details><summary>Answer</summary>

   0.65. Step 1 uses 0.2: $1 - 0.5 \times 0.2 = 0.9$. Step 2 uses the piled-up $0.2 + 0.3 = 0.5$: $0.9 - 0.5 \times 0.5 = 0.65$. With `zero_grad()` it would be $0.9 - 0.5 \times 0.3 = 0.75$.

   </details>

## Before moving on
<!-- bite: 771bcac6-de5b-466a-b538-7d1aa634f070 -->

A plain network treats every input on its own, so on a photo it ignores which pixels sit next to each other. **Next:** [[machine-learning/09-computer-vision/01-cnns|Convolutional Neural Networks]], networks built for images.

## Related
<!-- bite: 0511624b-6482-4fe0-86b3-a06a6834f1c7 -->
- [[machine-learning/07-linear-algebra-calculus-and-optimisation/03-optimization|optimization]]
- [[machine-learning/05-model-evaluation/01-evaluation-metrics-1|evaluation-metrics]]
- [[machine-learning/05-model-evaluation/07-overfitting-and-regularization-2|overfitting-and-regularization]]

## About this lesson
<!-- bite: ed7b9208-babc-4248-b899-c2085a3ffed3 -->

**Level:** reference. **Covers:** from the roadmap.sh `machine-learning` roadmap. The PyTorch training loop: the model, loss and optimizer, the loop itself, epochs, batches and steps, and moving to a GPU, with four worked examples (one gradient-descent step, a learning rate that is too high, forgetting `zero_grad()`, and steps per epoch). The worked examples and checks were added. The worked examples' numbers are asserted by `scripts/diagrams/ml_dl_examples.py`.
