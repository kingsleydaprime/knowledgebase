# Calculus for AI/ML

**Calculus, for machine learning, is about derivatives: a derivative tells you which direction to nudge a number to make some other number (usually a loss/error) go down.**

Training a model is, mechanically, computing a lot of derivatives and using them to adjust parameters — that's the entire connection between calculus and ML, and the three lessons below cover it without requiring a full calculus course.

## What you'll be able to do

By the end of this part you will be able to:

- find a derivative and say why a minimum sits where it is zero;
- collect derivatives for every parameter into a gradient;
- push a gradient through a chain of functions, which is backpropagation.

## Reading order
1. [[01-derivatives|01 — Derivatives]] — rate of change; why the minimum of a function is where the derivative is zero
2. [[02-gradients|02 — Gradients]] — derivatives for every parameter at once, collected into a vector
3. [[03-chain-rule|03 — Chain Rule (and Backpropagation)]] — how to get a gradient through a *chain* of functions — i.e. backpropagation

## Why you don't need to compute any of this by hand

Every deep learning framework (PyTorch, TensorFlow, JAX) implements automatic differentiation — given the forward computation, the framework derives the chain-rule gradient computation for you. What matters is understanding *what's happening conceptually* (covered in [[03-chain-rule|Chain Rule]]), not deriving gradients manually.

## Related

[[machine-learning/07-linear-algebra-calculus-and-optimisation/01-linear-algebra/index|Linear Algebra]] — gradients are vectors, and layers are matrix multiplications

[[machine-learning/07-linear-algebra-calculus-and-optimisation/03-optimization|03 — Optimization]] — where all three of these lessons get put to use in an actual training loop

## About this part

- **Level:** beginner to advanced; the chain rule is advanced.
