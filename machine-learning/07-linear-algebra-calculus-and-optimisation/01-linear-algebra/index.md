# Linear Algebra for AI/ML

Linear algebra is the language ML is written in because data and model parameters are almost always represented as vectors and matrices, and "run the model" almost always reduces to matrix multiplication. You don't need a full linear algebra course to get productive — you need to be fluent in the four notes below, and more importantly, *what each operation represents*, not just how to compute it.

## Reading order
1. [[01-vectors|01 — Vectors]] — **[Beginner]** — a list of numbers representing a data point, an embedding, or a direction
2. [[02-matrices|02 — Matrices]] — **[Beginner]** — a table of data, or a transformation — both readings matter
3. [[03-dot-product|03 — Dot Product]] — **[Intermediate]** — the operation that measures how aligned two vectors are; the basis of similarity/search
4. [[04-matrix-multiplication|04 — Matrix Multiplication]] — **[Intermediate]** — dot products, batched — what a neural network's forward pass actually is

## What you don't need to memorize upfront

Eigenvalues, singular value decomposition, and most of a formal linear algebra course are used *inside* specific algorithms (PCA for dimensionality reduction, for instance) but aren't needed to understand how a neural network works day-to-day. The four notes above cover the vast majority of what shows up when reading about how models work; treat anything beyond them as "look it up when a specific technique needs it," not a prerequisite to start.

## Related

[[machine-learning/07-linear-algebra-calculus-and-optimisation/02-calculus/index|calculus]] — the other half of how training actually works

[[machine-learning/01-foundations-of-ml/02-what-is-a-model|What Is a Model]]

- [[ai-engineering/02-how-llms-work/index|llms]] — embeddings and attention are built directly on these operations
