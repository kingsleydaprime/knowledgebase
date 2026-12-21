# 08 — Deep Learning

**Deep learning is machine learning with neural networks: layers of simple units whose weights are learned from data.**

It is the foundation the computer vision, sequence-model and generative sections all build on.

## What you'll be able to do

By the end of this section you will be able to:

- build a perceptron and an MLP, count its parameters and choose activation functions;
- run forward propagation by hand, with softmax and cross-entropy, and explain backpropagation;
- write a PyTorch training loop: forward, loss, backward, step.

## Lessons

1. [[machine-learning/08-deep-learning/01-neural-network-fundamentals-1|01 — Neural Network Fundamentals 1]] — neurons, the perceptron and MLP, counting parameters, and activation functions
2. [[machine-learning/08-deep-learning/02-neural-network-fundamentals-2|02 — Neural Network Fundamentals 2]] — forward propagation by hand, softmax and cross-entropy, backpropagation and the key training settings

**Optional detour (02a)**, after 02:

- [[machine-learning/08-deep-learning/02a-backpropagation-by-hand|02a — Optional: Backpropagation by Hand]]: one full training step on a 2-2-1 network, with deltas, weight updates, a Gaussian activation and momentum.

3. [[machine-learning/08-deep-learning/03-training-loop-in-pytorch|03 — Training Loop in PyTorch]] — the same ideas as real code: the forward/loss/backward/step loop

## Related

[[machine-learning/07-linear-algebra-calculus-and-optimisation/02-calculus/index|Calculus]] — the gradients/chain-rule backprop is built on

[[machine-learning/09-computer-vision/index|Computer Vision]] and [[machine-learning/10-sequence-models-and-nlp/index|Sequence Models & NLP]] — specialized architectures on top of these fundamentals

## About this section

- **Level:** intermediate to advanced.
- **Sources:** the roadmap.sh machine-learning roadmap.
- **Not covered yet:** Mama Put project steps.
