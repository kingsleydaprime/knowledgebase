# 08 — Deep Learning

**Deep learning is machine learning with neural networks: layers of simple units whose weights are learned from data.**

It is the foundation the computer vision, sequence-model and generative sections all build on.

## What you'll be able to do

By the end of this section you will be able to:

- train a perceptron by hand, draw its line, and say which problems it can and can't solve;
- build an MLP, count its parameters and choose activation functions;
- run forward propagation by hand, with softmax and cross-entropy, and explain backpropagation;
- write a PyTorch training loop: forward, loss, backward, step.

## Lessons

1. [[machine-learning/08-deep-learning/01-the-perceptron-1|01 — The Perceptron 1]]: one neuron, its score, and the slope and intercept of its line
2. [[machine-learning/08-deep-learning/02-the-perceptron-2|02 — The Perceptron 2]]: how it learns from its mistakes, by hand and in Python
3. [[machine-learning/08-deep-learning/03-the-perceptron-3|03 — The Perceptron 3]]: linear separability, why XOR is impossible, and the ways round it
4. [[machine-learning/08-deep-learning/04-neural-network-fundamentals-1|04 — Neural Network Fundamentals 1]] — layers of neurons, the MLP, counting parameters, and activation functions
5. [[machine-learning/08-deep-learning/05-neural-network-fundamentals-2|05 — Neural Network Fundamentals 2]] — forward propagation by hand, softmax and cross-entropy, backpropagation and the key training settings
6. [[machine-learning/08-deep-learning/06-backpropagation-by-hand|06 — Backpropagation by Hand]]: one full training step on a 2-2-1 network, with deltas, weight updates, a Gaussian activation and momentum.
7. [[machine-learning/08-deep-learning/07-training-loop-in-pytorch|07 — Training Loop in PyTorch]] — the same ideas as real code: the forward/loss/backward/step loop

## Related

[[machine-learning/07-linear-algebra-calculus-and-optimisation/02-calculus/index|Calculus]] — the gradients/chain-rule backprop is built on

[[machine-learning/09-computer-vision/index|Computer Vision]] and [[machine-learning/10-sequence-models-and-nlp/index|Sequence Models & NLP]] — specialized architectures on top of these fundamentals

## About this section

- **Level:** intermediate to advanced.
- **Sources:** the roadmap.sh machine-learning roadmap.
- **Not covered yet:** Mama Put project steps.
