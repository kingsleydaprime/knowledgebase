---
id: c83616f5-41da-451f-9928-75c8b6125af3
---

# Convolutional Neural Networks (CNNs)

A CNN is a neural network that scans an image in small patches with a shared filter.

## What a CNN is
<!-- bite: 1d93296e-a77e-47e8-b07e-e920795abf32 -->

A CNN is a neural network architecture built around scanning small local patches of an image with a shared, learned filter, rather than treating every pixel as an independent input the way a plain fully-connected layer would. That single design choice — reusing the same small filter across the whole image — is what makes CNNs practical for images at all, and it's built directly on the [[04-matrix-multiplication|matrix multiplication]] covered in the maths notes.

Next: why a plain network on raw pixels doesn't work, then the convolution itself.

## Why not just use a plain fully-connected layer on raw pixels?
<!-- bite: 2d866863-2c5b-4cc2-bbff-f3d2bb63c3f9 -->

A modest 224×224 color image has over 150,000 individual pixel values. A fully-connected layer connecting every pixel to even a modest number of neurons would need an enormous number of parameters — and worse, it would treat a cat in the top-left corner of an image as a completely different pattern from the same cat shifted to the bottom-right, since a plain layer has no built-in notion that "the same pattern can appear anywhere in the image." Convolution solves both problems: far fewer parameters (one small filter, reused everywhere) and a filter that recognizes a pattern regardless of where in the image it appears.

## The convolution operation
<!-- bite: 476930d6-9611-4bb7-91b3-bcbbcc60e4c7 -->

A filter (a small grid of numbers, say 3×3) slides across the image, and at each position, computes a [[03-dot-product|dot product]] between the filter and the patch of image underneath it, producing one output value per position.

```text
image patch:      filter:          dot product:
1 2 0             1 0 -1
3 1 2      x      1 0 -1     ->    (1*1+2*0+0*-1) + (3*1+1*0+2*-1) + (0*1+1*0+2*-1)
0 1 2             1 0 -1           = 1 + 1 + (-2) = 0
```

Different filters detect different patterns — one might respond strongly to vertical edges, another to a particular texture. Early in training these filters are random; training (via [[03-chain-rule|backpropagation]], same as any other layer) shapes them into detectors for whatever patterns are actually useful for the task.

## Seeing the filter slide
<!-- bite: 523e837f-d1f7-4b13-b54c-ac81c7064d92 -->

The worked patch from above sits in the top-left corner of a 5 × 5 image. Multiply it by the filter and add, and you get 0, the first output. Slide one step and repeat to fill the 3 × 3 output.

![A 5 by 5 image with its top-left 3 by 3 patch highlighted, the 3 by 3 filter, and the 3 by 3 output whose first cell, 0, comes from that patch.](../images/convolution.svg)

## Layers get more abstract with depth
<!-- bite: 50b639ee-69fa-4bc8-9878-83b02a76cbcc -->

Early convolutional layers tend to learn simple, general patterns — edges, corners, color blobs. Layers deeper in the network combine those into increasingly complex, task-specific patterns — textures, then parts (an eye, a wheel), then whole objects. This progressive abstraction is exactly what makes [[03-transfer-learning|transfer learning]] work: the early layers' edge/texture detectors are useful for almost any image task, so they don't need to be relearned from scratch for a new problem.

## Pooling — shrinking the representation
<!-- bite: d919de7a-9a66-4d97-a72b-275a7d2a2c1f -->

Between convolutional layers, a pooling operation (commonly max pooling: take the largest value in each small region) reduces the spatial size of the representation, cutting computation for later layers and adding a degree of tolerance to small shifts/distortions in exactly where a pattern appears.

```python
import torch.nn as nn

model = nn.Sequential(
    nn.Conv2d(in_channels=3, out_channels=16, kernel_size=3, padding=1),
    nn.ReLU(),
    nn.MaxPool2d(kernel_size=2),      # halves the spatial dimensions
    nn.Conv2d(16, 32, kernel_size=3, padding=1),
    nn.ReLU(),
    nn.MaxPool2d(kernel_size=2),
    nn.Flatten(),
    nn.Linear(32 * 56 * 56, 10),       # final classification layer, exact size depends on input dimensions
)
```

## Vision Transformers — the newer alternative
<!-- bite: ea1111ff-3bbd-4c73-977e-a092e4419b9d -->

More recent vision models increasingly use the same attention mechanism LLMs use (see [[ai-engineering/02-how-llms-work/index|llms]]) instead of, or alongside, convolution — splitting an image into fixed-size patches, treating each patch like a "token," and applying self-attention across them. CNNs remain common, well-understood, and often more data-efficient for smaller datasets; Vision Transformers tend to need more training data to reach their full potential but can outperform CNNs at scale.

## Gotchas
<!-- bite: 9fe4e70c-309c-4484-9170-06dbe3eddf8c -->

- Input images need consistent sizing before batching (resize/crop to a fixed resolution) — a CNN's later fully-connected layers are usually tied to a specific expected input size, so mismatched dimensions are a common early error.
- Very deep CNNs face the same vanishing-gradient risk as any very deep network (see [[03-chain-rule|chain-rule]]) — modern architectures address this with residual/skip connections, worth recognizing by name even without implementing one from scratch immediately.

## Check your understanding
<!-- bite: fbf1a040-cbe4-470e-8fdf-709cf8dd1724 -->

Try each one before you open the answer.

1. <!-- q: exact id="1ab46fe6" answer="0" accept="zero" -->
   The image patch is `[[1, 2, 0], [3, 1, 2], [0, 1, 2]]` and the filter is `[[1, 0, -1], [1, 0, -1], [1, 0, -1]]`. What value does the convolution produce at this position?

   <details><summary>Answer</summary>

   0. Row by row: (1 + 0 + 0) + (3 + 0 − 2) + (0 + 0 − 2) = 1 + 1 − 2 = 0.

   </details>

2. <!-- q: mcq id="22c8bd82" -->
   Which problems of a plain fully-connected layer on raw pixels does convolution solve? Choose all that apply.

   - [x] Far too many parameters
   - [x] A pattern in one corner looks like a different pattern somewhere else
   - [ ] It needs labels

   <details><summary>Answer</summary>

   The first two. One small filter reused everywhere needs far fewer parameters, and it recognizes a pattern wherever it appears. Both kinds of network need labels.

   </details>

3. <!-- q: gap id="7307c9e8" answers="max" -->
   Fill in the gap. The common pooling operation that keeps the largest value in each small region is ___ pooling.

   <details><summary>Answer</summary>

   Max pooling. It shrinks the representation and adds tolerance to small shifts.

   </details>

4. <!-- q: mcq id="41a7c0e6" -->
   What do the early layers of a CNN usually learn?

   - [x] Simple patterns like edges, corners and colour blobs
   - [ ] Whole objects like faces and cars
   - [ ] The class labels

   <details><summary>Answer</summary>

   Simple, general patterns. Deeper layers combine them into textures, parts and then whole objects.

   </details>

5. <!-- q: open id="0e0c3327" -->
   When might you choose a CNN over a Vision Transformer?

   <details><summary>Answer</summary>

   When the dataset is smaller. CNNs are well understood and often more data-efficient. Vision Transformers usually need more training data, but can outperform CNNs at large scale.

   </details>

## Flashcards
<!-- bite: c732dd3e-c2fd-46f8-8108-ece4ce89f922 -->

1. <!-- card: id="a08a4f1d" --> What is a convolutional neural network (CNN)?

   <details><summary>Answer</summary>

   A neural network that scans an image in small patches with a shared, learned filter, instead of treating every pixel as a separate input.

   </details>

2. <!-- card: id="a8e3c775" --> What is a filter in a CNN, and what does it compute?

   <details><summary>Answer</summary>

   A small grid of numbers (say $3 \times 3$) that slides across the image. At each position it takes the dot product with the patch underneath, giving one output value.

   </details>

3. <!-- card: id="e8e9e974" --> How do a CNN's filters become useful pattern detectors?

   <details><summary>Answer</summary>

   They start as random numbers. Training by backpropagation shapes them into detectors for the patterns the task needs.

   </details>

4. <!-- card: id="218be231" --> What do the deeper layers of a CNN learn?

   <details><summary>Answer</summary>

   Combinations of the simple early patterns: textures, then parts (an eye, a wheel), then whole objects.

   </details>

5. <!-- card: id="0c8bd588" --> What does pooling do in a CNN?

   <details><summary>Answer</summary>

   It shrinks the representation, which cuts computation for later layers and makes the network tolerate small shifts in where a pattern appears.

   </details>

6. <!-- card: id="5f49082a" --> How does a Vision Transformer read an image?

   <details><summary>Answer</summary>

   It cuts the image into fixed-size patches, treats each patch like a token, and applies self-attention across them.

   </details>

7. <!-- card: id="b0bd54d7" --> Why must images be resized to one size before going into a CNN?

   <details><summary>Answer</summary>

   The later fully-connected layers expect one fixed input size, so mismatched images cause errors.

   </details>

8. <!-- card: id="aee89e17" --> How do very deep CNNs avoid vanishing gradients?

   <details><summary>Answer</summary>

   With residual (skip) connections.

   </details>

## Before moving on
<!-- bite: 279c0653-91a2-4828-9c7b-174381ff75c7 -->

A CNN needs its images loaded, resized, and lots of them. **Next:** [[machine-learning/09-computer-vision/02-image-data-and-augmentation|Image Data & Augmentation]], preparing images and making more from the ones you have.

## Related
<!-- bite: 3d3e5c8b-e00a-482b-a6af-50faff6f8f30 -->
- [[02-image-data-and-augmentation|image-data-and-augmentation]]
- [[03-transfer-learning|transfer-learning]]
- [[04-matrix-multiplication|matrix-multiplication]]
