# 08 — Deep Learning

Neural networks: how they're built, how they learn, and how to actually train one. The foundation the CV, sequence-model, and generative sections all build on. Part of the [[machine-learning/index|ML Engineer track]].

1. [[machine-learning/08-deep-learning/01-neural-network-fundamentals-1|01 — Neural Network Fundamentals 1]] — **[Intermediate → Advanced]** — neurons, the perceptron and MLP, counting parameters, and activation functions
2. [[machine-learning/08-deep-learning/02-neural-network-fundamentals-2|02 — Neural Network Fundamentals 2]] — **[Intermediate → Advanced]** — forward propagation by hand, softmax and cross-entropy, backpropagation and the key training settings

**Optional detour (02a)**, after 02:

- [[machine-learning/08-deep-learning/02a-backpropagation-by-hand|02a — Optional: Backpropagation by Hand]]: one full training step on a 2-2-1 network, with deltas, weight updates, a Gaussian activation and momentum.

3. [[machine-learning/08-deep-learning/03-training-loop-in-pytorch|03 — Training Loop in PyTorch]] — **[Intermediate]** — the same ideas as real code: the forward/loss/backward/step loop

## Related

[[machine-learning/07-linear-algebra-calculus-and-optimisation/02-calculus/index|Calculus]] — the gradients/chain-rule backprop is built on

[[machine-learning/09-computer-vision/index|Computer Vision]] and [[machine-learning/10-sequence-models-and-nlp/index|Sequence Models & NLP]] — specialized architectures on top of these fundamentals
