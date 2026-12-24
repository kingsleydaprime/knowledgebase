---
id: e9a62418-04f7-4382-a1df-ad9d8e642044
---

# Overfitting and Regularization 2: Regularization

**Regularization is any change that makes memorising harder, so the model has to learn the general pattern instead.**

## Before you start
<!-- bite: 28111268-35f1-45fd-ae35-3eaa4f02eb79 -->

Read [[machine-learning/05-model-evaluation/06-overfitting-and-regularization-1|Overfitting and Regularization 1]] first: you need over-fitting, under-fitting, and the training and validation loss curves.

After this lesson you will be able to:

- name ways to fix an over-fitting model;
- calculate an L2-penalised loss, and see how $\lambda$ changes which model wins;
- apply early stopping with patience to a list of validation losses.

## What regularization is
<!-- bite: 42982c44-e2f6-49ae-96ca-38f17824102b -->

Overfitting and Regularization 1 showed a model memorising its training data. But how do we stop it? That's regularization. Overfitting and Regularization 1 showed the problem: a model that memorises its training data. Some techniques change the loss, some change training, and some change the data.

Next: the first one, a penalty on large weights.

## Regularization techniques
<!-- bite: 31d73974-3d2d-4b29-be20-51befd789a3a -->

The first technique is L2 regularization, and it works on the model's weights. Weights came up back in [[machine-learning/01-foundations-of-ml/02-what-is-a-model|What Is a Model]]; just to remind you, a weight is one of the numbers a model learns, like the 71 and −15 in the Mama Put model. So what does L2 do with them?

**L2 regularization (weight decay)** — add a penalty to the loss proportional to the size of the model's weights, discouraging any single weight from growing very large. Large weights tend to make a model extremely sensitive to small input changes — exactly the kind of fragile, memorization-prone behavior overfitting produces.

## The L2 formula
<!-- bite: e537eb55-eae8-4e9b-9d3d-5b070bbd4386 -->

So how big is the penalty, exactly? As a formula, with weights $w_1, \dots, w_n$:

$$
\text{total loss} = \text{data loss} + \lambda \sum_{i=1}^{n} w_i^2
$$

The data loss is the usual loss on the training data, such as the MSE. $\lambda$ (lambda) sets the strength of the penalty: $\lambda = 0$ means no penalty, and a bigger $\lambda$ pushes the model harder towards small weights. In PyTorch, `weight_decay` sets this strength.

```python
optimizer = torch.optim.Adam(model.parameters(), lr=0.001, weight_decay=1e-4)  # PyTorch's built-in L2 penalty
```

## Seeing the penalty pull a weight down
<!-- bite: 15688d39-3117-4297-a1b6-bfe99f61565f -->

![The L2 penalty for one weight w, with a data loss of (w - 3) squared, lowest at w = 3. Adding lambda times w squared pulls the lowest point of the total loss towards 0: with lambda 0 it stays at w = 3, with lambda 0.5 it moves to w = 2, and with lambda 2 to w = 1. A bigger lambda means a smaller weight](../images/sweep-l2-pull.svg)

One weight, with a data loss of $(w - 3)^2$ that is lowest at $w = 3$. Adding $\lambda w^2$ moves the lowest point of the total towards 0: to $w = 2$ with $\lambda = 0.5$, and to $w = 1$ with $\lambda = 2$.

## Worked example 1: the L2 penalty picks a model
<!-- bite: 661f8688-32d3-4815-96c0-8e6c617d6546 -->

Two models fit the same training data:

| Model | Weights | Data loss |
| --- | --- | --- |
| A | $w_1 = 3$, $w_2 = -4$ | 0.50 |
| B | $w_1 = 1$, $w_2 = 1$ | 0.70 |

A fits the training data better, but with big weights.

**Step 1: sum the squared weights.** A: $3^2 + (-4)^2 = 9 + 16 = 25$. B: $1^2 + 1^2 = 2$.

**Step 2: total loss with $\lambda = 0.1$.** A: $0.50 + 0.1 \times 25 = 3.0$. B: $0.70 + 0.1 \times 2 = 0.9$. B has the lower total, so training prefers B.

**Step 3: total loss with $\lambda = 0.001$.** A: $0.50 + 0.001 \times 25 = 0.525$. B: $0.70 + 0.001 \times 2 = 0.702$. Now A wins: the penalty is too small to matter.

So $\lambda$ decides how much a close fit is worth against small weights. Too small and the model can still over-fit; too big and it under-fits.

## Seeing example 1
<!-- bite: 626f5b5b-5fd0-452b-a3a5-ad6acfa9789d -->

The orange part of each bar is the penalty. At $\lambda = 0.1$ it swamps model A; at $\lambda = 0.001$ it almost vanishes.

![Model A, weights 3 and −4, data loss 0.50; model B, weights 1 and 1, data loss 0.70. With λ = 0.1 the totals are 3.0 and 0.9, so B wins. With λ = 0.001 they are 0.525 and 0.702, so A wins.](../images/of-ex3-l2-penalty.svg)

## Regularization: dropout and early stopping
<!-- bite: f3d1362b-82a6-4c38-b143-b7cbd232e33d -->

Two more regularization techniques, both used while training.

First, dropout. But what does it drop?

**Dropout** — during training, randomly zero out a fraction of a layer's neurons on each forward pass, forcing the network to not rely too heavily on any single neuron or narrow path through the network. Disabled automatically at inference time (this is part of why `model.eval()` matters, see [[machine-learning/08-deep-learning/07-training-loop-in-pytorch|training-loop-in-pytorch]]).

```python
nn.Dropout(p=0.5)   # zero out 50% of activations during training
```

Next, early stopping. But stop what, and when?

**Early stopping** — track validation loss during training and stop (or restore the best-seen checkpoint) once it stops improving, rather than training for a fixed number of epochs regardless of what validation performance is doing. Directly targets the exact symptom shown in the loss-curve picture in [[machine-learning/05-model-evaluation/06-overfitting-and-regularization-1|Overfitting and Regularization 1]]. **Patience** is how many epochs in a row validation loss may fail to improve before you stop.

## Worked example 2: early stopping with patience 2
<!-- bite: a56c85cf-3d05-4a53-a5de-e1275430d7a4 -->

A network's losses after each epoch:

| Epoch | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Training loss | 0.88 | 0.65 | 0.50 | 0.41 | 0.34 | 0.28 | 0.23 |
| Validation loss | 0.90 | 0.70 | 0.58 | 0.52 | 0.50 | 0.51 | 0.53 |

With patience 2, keep the best validation loss so far and count the epochs since it last improved:

- Epochs 1 to 5: validation loss falls every time. The best is 0.50, at epoch 5, and the count is 0.
- Epoch 6: 0.51 is not below 0.50. Count 1.
- Epoch 7: 0.53 is not below 0.50. Count 2, which equals the patience, so stop.

Training stops after epoch 7 and restores the weights from epoch 5. Training loss was still falling at epoch 7, so it could never have told you when to stop.

## Seeing example 2
<!-- bite: 2ec528e6-b8e9-44f4-a306-eeba9c0b498c -->

Validation loss bottoms out at epoch 5; two epochs without improvement trigger the stop.

![Training loss falls every epoch. Validation loss falls to 0.50 at epoch 5, then rises to 0.51 and 0.53. With patience 2, training stops after epoch 7 and restores epoch 5.](../images/of-ex4-early-stopping.svg)

## Regularization: more data, real or made-up
<!-- bite: 2e2d744a-a4d2-42d2-b72a-9778f6c2664d -->

The last two techniques work on the data instead of the model.

First, data augmentation. But what does that mean? Making new training examples out of the ones you already have.

**Data augmentation** — artificially expand the effective size/diversity of the training set (rotating/cropping images, paraphrasing text) so the model sees more variation and has a harder time simply memorizing exact training examples (covered concretely for images in [[02-image-data-and-augmentation|image-data-and-augmentation]]).

**More data** — often the single most effective fix, when available: a model has a much harder time memorizing noise in a dataset large enough that noise doesn't repeat in exploitable patterns.

## The bias-variance tradeoff, briefly
<!-- bite: 9e117709-4c31-40ab-b4b2-c17c357a8d6f -->

Underfitting is "high bias" (the model's assumptions are too simple to capture the pattern); overfitting is "high variance" (the model is too sensitive to the specific noise in this particular training set). Model complexity, training time, and regularization strength all trade off between these two failure modes — pushing too hard against one risks sliding into the other, which is why regularization strength is itself a setting to tune, not something to maximize blindly.

## Gotchas
<!-- bite: 4f727539-5ec1-4bde-ae64-e06da21202a4 -->

- Adding regularization doesn't fix underfitting — if a model is already too simple or undertrained, more dropout or weight decay makes it worse, not better. Diagnose which failure mode is actually happening before choosing a fix.
- A model that looks great on the validation set after many rounds of tuning against that same validation set can still be subtly overfit *to the validation set* (see the gotcha in [[03-train-val-test-splits|train-val-test-splits]]) — the untouched test set is the real check.

## Check your understanding
<!-- bite: c4c5c1fb-8bb9-4fee-8fa8-802d6e0e3b60 -->

Try each one before you open the answer.

1. <!-- q: mcq id="6a90c729" -->
   A model scores badly on both the training data and the validation data. Will adding dropout help?

   - [ ] Yes, dropout fixes any bad model
   - [x] No, this is under-fitting, and regularization makes it worse

   <details><summary>Answer</summary>

   No. Bad on both means under-fitting: the model is too simple or under-trained. The fix is a bigger model, more training or better features, the opposite of regularization.

   </details>

2. <!-- q: mcq id="162d78f0" -->
   Which of these fight over-fitting? Choose all that apply.

   - [x] L2 regularization (weight decay)
   - [x] Dropout
   - [x] Early stopping
   - [x] Data augmentation and more data
   - [ ] Training for many more epochs

   <details><summary>Answer</summary>

   The first four. Training longer past the point where validation loss bottoms out makes over-fitting worse.

   </details>

3. <!-- q: mcq id="458c3910" -->
   With L2 regularization, total loss = data loss + $\lambda$ × (sum of squared weights). What happens as $\lambda$ gets bigger?

   - [x] The model is pushed towards smaller weights
   - [ ] The model fits the training data more closely
   - [ ] Nothing changes during training

   <details><summary>Answer</summary>

   The model is pushed towards smaller weights, because big weights now cost more. Too big a $\lambda$ and the model under-fits.

   </details>

## Check your understanding: worked problems
<!-- bite: 6b8a8b03-b67b-44a7-865f-866cbe8e7a00 -->

Work each one out on paper first, then type your answer.

1. <!-- q: exact id="9cadc909" answer="0.85" tolerance="0.001" -->
   A model has weights 2, −1 and 2 and a data loss of 0.40. With L2 regularization and $\lambda = 0.05$, what is its total loss?

   <details><summary>Answer</summary>

   0.85. The squared weights add to $4 + 1 + 4 = 9$, so the total is $0.40 + 0.05 \times 9 = 0.85$.

   </details>

2. <!-- q: exact id="5b620184" answer="5" accept="five|epoch 5" -->
   Validation loss after epochs 1 to 8 is 0.80, 0.62, 0.55, 0.57, 0.54, 0.56, 0.58 and 0.60. Early stopping uses patience 2. From which epoch are the weights restored?

   <details><summary>Answer</summary>

   Epoch 5. Epoch 4 (0.57) is worse than 0.55, so the count is 1. Epoch 5 (0.54) is a new best, so the count goes back to 0. Epochs 6 and 7 are both worse, so training stops after epoch 7 and restores epoch 5.

   </details>

## Before moving on
<!-- bite: d481a9c3-46b8-4030-8b14-5b886c091360 -->

Regularization makes memorising harder. L2 penalises big weights, with $\lambda$ setting the strength; dropout switches off random neurons; early stopping keeps the weights from the epoch with the lowest validation loss; and more data, real or augmented, leaves less noise to memorise. None of it helps a model that under-fits.

**Next:** [[machine-learning/05-model-evaluation/08-validation-and-tuning-1|Validation and Tuning 1]]. $\lambda$ and patience are settings you choose. To choose them fairly you need a steadier score than one train/test split gives: cross-validation.

## Related
<!-- bite: c1767685-e99b-4ad9-b0e4-6e6dfdbdcb82 -->
- [[03-train-val-test-splits|train-val-test-splits]]
- [[machine-learning/05-model-evaluation/01-evaluation-metrics-1|evaluation-metrics]]
- [[machine-learning/08-deep-learning/07-training-loop-in-pytorch|training-loop-in-pytorch]]

## About this lesson
<!-- bite: 12266fee-ea61-4f1e-9010-b9d92feb7bc5 -->

**Level:** Intermediate. **Covers:** regularization (L2 weight decay, dropout, early stopping, data augmentation and more data) and the bias-variance trade-off, with two worked examples (an L2 penalty at two strengths, and early stopping with patience 2). Part 2 of 2 on overfitting and regularization. The regularization part comes from the roadmap.sh machine-learning roadmap. **Source:** SSG 535 (Introduction to Machine Learning) class notes, 2025/2026 first semester. The wording is kept from the notes; the worked examples, headings, links and checks were added. The worked examples' numbers are asserted by `scripts/diagrams/ml_validation_examples.py`. Split from the longer lesson on 2026-12-04, so each part fits one sitting.
