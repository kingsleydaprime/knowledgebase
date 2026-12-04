---
id: 55841861-753f-4e7e-b730-81d682331b3b
---

# Parametric and Non-Parametric Classifiers 1: The Course's Tree and Two Definitions

A parametric classifier assumes a fixed shape for each class's data; a non-parametric one lets the data decide the shape.

## Before you start
<!-- bite: d451536e-2250-4b25-912a-b9153c028c7c -->

Read [[machine-learning/06-classical-ml/32-pattern-recognition-2|Pattern Recognition 2]] first, especially the nearest-mean classifier and the disadvantages of statistical models.

After this lesson you will be able to:

1. draw the course's tree of classifiers and place parametric and non-parametric classifiers on it;
2. define parametric and non-parametric classifiers, in the course's words and the standard statistical way;
3. say where the course's tree and the standard definition disagree.

## What parametric and non-parametric mean
<!-- bite: b8ea9f78-957c-4157-a695-02da884adf9a -->

Many classifiers work by asking, for a new example: how likely is this value under class A, and how likely under class B? Then they pick the more likely class. To answer, they need each class's **probability density**: a curve showing which values are common in that class and which are rare.

There are two ways to get that curve:

1. **Assume its shape**, usually a bell curve (Gaussian), and just estimate a few numbers that pin it down, such as the mean and the variance. That's **parametric**.
2. **Don't assume a shape.** Build the curve directly from the training points: lots of points nearby means high density. That's **non-parametric**.

The paper your course uses puts it simply: a parametric classifier is based on the statistical probability distribution of each class; non-parametric classifiers are used when the density function is unknown, and they estimate it.

## Think of it like this
<!-- bite: ec498567-62a1-4f5a-bddb-99b86f0abaa5 -->

You want to describe where children in your class live. One way: "most of them live around the school, spread out roughly evenly in all directions", which needs only two facts, the centre and how spread out. Another way: mark every child's house on a map. The first is quick and tidy, but if half the class actually lives in one estate to the north and half in another to the south, "around the school" is badly wrong: almost nobody lives right at the school. The map with every house is bigger, but it can't be wrong about the shape.

**Where the analogy stops working.** A map with every house is perfect for the children you have. A classifier must also guess about *new* children, and with very few houses marked, the map can be patchy and noisy. That's where the simple description can win.

## The course's tree of classifiers
<!-- bite: 5474df9e-6395-43aa-9fe8-71235fe1a718 -->

Your notes and the course paper (Kumar and Sahoo, 2012) arrange classifiers in this tree:

![The course tree of classifiers: classification splits into supervised and unsupervised; supervised splits into probabilistic and geometric; probabilistic is density based, which splits into parametric (Bayesian, multivariate Gaussian, MLC, naive Bayes, decision tree, SVM, minimal distance) and non-parametric (KNN, kernel density or Parzen, logistic regression, MLP, neural network); unsupervised lists ART, ISODATA, fuzzy C-means, K-means and genetic algorithms.](../images/pr-classifier-tree.svg)

## Reading the tree
<!-- bite: ea9f0a2b-ca15-45a9-94af-bd16ec0a1a6a -->

Read the tree from the top:

1. **Classification** splits into **supervised** (learning from labelled examples, "with a supervisor") and **unsupervised** (learning from observations without labels, which is clustering).
2. Supervised splits into **probabilistic based** (using probability densities) and **geometric based** (using distances and boundaries).
3. Probabilistic classifiers are **density based**, and those split into **parametric** and **non-parametric**.

## The two lists in the tree
<!-- bite: 101e9f9c-7456-4bdc-ab61-bffb515d041d -->

The tree's lists, as the course gives them, which you should know for the exam:

1. **Parametric:** Bayesian, multivariate Gaussian, MLC (maximum likelihood classifier), naive Bayes, decision tree, SVM, classification tree, minimal distance classifier.
2. **Non-parametric:** K-nearest neighbour, kernel density estimation, logistic regression, multilayer perceptron, Parzen, artificial neural network, Euclidean distance, neural network.
3. **Unsupervised:** ART 1, ART 2, ART 3, ART Star, fuzzy ART, ISODATA, fuzzy C-means, bootstrapping local, K-means, genetic algorithm.

## The standard definition
<!-- bite: e78200fd-9ca5-4379-be34-2a45ffe52d2b -->

Statisticians define the two words more precisely, and it's worth knowing because it explains *why* a classifier is one or the other:

1. **A parametric model** has a **fixed number of parameters**, decided before seeing the data. However much data you give it, the model stays the same size. A Gaussian class model has 2 numbers per feature (mean and variance), whether you train on 10 points or 10 million.
2. **A non-parametric model** has no fixed form; its size **grows with the data**. KNN keeps every training point; a Parzen window estimate is built from every point.

By this standard definition, naive Bayes with Gaussians, the multivariate Gaussian and minimal-distance classifiers are parametric, and KNN, Parzen windows and kernel density estimation are non-parametric, exactly as in the course's tree.

## Where the course's tree disagrees
<!-- bite: f4d77e35-3c9e-4192-9a69-ffbd9ba7a288 -->

A few entries in the course's tree go against the standard definition:

1. **Logistic regression** and a **multilayer perceptron** of fixed size have a fixed number of weights, so statisticians call them *parametric*. The tree lists them as non-parametric.
2. **Decision trees** grow more branches as data grows, and **kernel SVMs** keep a subset of training points (the support vectors), so both are usually called *non-parametric*. The tree lists them as parametric.

For the SSG 518 exam, give the course's lists. In a viva or a job interview, say the standard definition and note the difference. Knowing why they disagree shows you understand the idea, not just the list.

## Terms used in this lesson
<!-- bite: 4dcd3c96-759e-4599-bdd5-ebf896ec58b0 -->

1. **Probability density**: This is a curve showing how common each value is in a class. High density means values like that are common.
2. **Parametric classifier**: This is a classifier that assumes each class's density has a fixed shape, such as a Gaussian, and learns a fixed number of parameters that describe it.
3. **Non-parametric classifier**: This is a classifier that assumes no fixed shape and estimates the density from the training points themselves, so its size grows with the data.
4. **Gaussian**: This is also known as the **normal distribution** or bell curve. It's described by two parameters, the mean and the variance.

## More terms used in this lesson
<!-- bite: 5ef328f5-aaf5-4531-874c-ca4d9caf25b1 -->

5. **MLC (maximum likelihood classifier)**: The letters stand for those words. It's a parametric classifier that assigns an example to the class under whose fitted distribution it is most likely.

## Common pitfalls and traps
<!-- bite: 1e8e7f1d-3d4d-4a9b-8261-d656c4170539 -->

- **Thinking non-parametric means "no parameters at all".** It means no *fixed* number of parameters; the model's size grows with the data. A Parzen window still has a width you choose.
- **Mixing up the course's lists and the standard definition.** For the exam, use the course's tree. Know where they disagree.

## Check your understanding
<!-- bite: a6d8cec5-a2ea-48d2-968a-a4e100c50204 -->

Try each one before you open the answer.

1. <!-- q: mcq id="c104c87e" -->
   In the course's tree of classifiers, which are listed as parametric? (choose all that apply)

   - [x] Naive Bayes
   - [x] Multivariate Gaussian
   - [ ] K-nearest neighbour
   - [x] Minimal distance classifier
   - [ ] Parzen

   <details><summary>Answer</summary>

   Naive Bayes, multivariate Gaussian and the minimal distance classifier. KNN and Parzen are non-parametric.

   </details>

2. <!-- q: mcq id="67a7f9e4" -->
   By the standard statistical definition, what makes a model non-parametric?

   - [ ] It has no settings at all
   - [x] Its size (number of parameters) grows with the amount of training data
   - [ ] It is always a neural network
   - [ ] It assumes every class is a Gaussian

   <details><summary>Answer</summary>

   Its size grows with the data, as KNN keeps every training point. A parametric model has a fixed number of parameters however much data it sees.

   </details>

3. <!-- q: gap id="fa465b36" answers="fixed;data|training data" -->
   Fill in the gaps. A parametric classifier learns a ___ number of parameters, whatever the size of the training set. A non-parametric classifier grows with the ___.

   <details><summary>Answer</summary>

   Fixed, then data. A Gaussian per class is always a mean and a variance; a Parzen window or KNN keeps the training points themselves.

   </details>

## Before moving on
<!-- bite: f70cc489-0bba-4918-809e-7a8dd218cd21 -->

You're done when you can draw the course's classifier tree, give both definitions of parametric and non-parametric, and say where they disagree.

Recap: parametric classifiers assume a fixed shape (usually a Gaussian) and learn a few parameters; non-parametric ones estimate the density from the points, so they grow with the data. The course's tree splits supervised, probabilistic, density-based classifiers into the two lists; a few of its entries differ from the standard definition.

**Next:** [[machine-learning/06-classical-ml/35-parametric-and-non-parametric-classifiers-2|Parametric and Non-Parametric Classifiers 2]]. Definitions stick better with numbers. Next: a Gaussian and a Parzen window on the same data, and why they disagree.

## Related
<!-- bite: e74476d3-092f-4093-8e58-e549d9b88798 -->

- [[machine-learning/06-classical-ml/01-k-nearest-neighbours-1|K-Nearest Neighbours 1]]: the most common non-parametric classifier.
- [[machine-learning/06-classical-ml/16-naive-bayes-1|Naive Bayes 1]]: Gaussian naive Bayes, a parametric classifier.

## About this lesson
<!-- bite: 3f5ceb9f-e866-4d79-99a8-3e8bc3cafea6 -->

**Level:** intermediate. Lesson 34 of the classical ML section, part 1 of 4 on parametric and non-parametric classifiers. It covers the course's classifier tree and both definitions. Split from the longer lesson on 2026-12-04, so each part fits one sitting.

**Source:** University of Lagos SSG 518 class notes (the classification tree, 07/02/26) and the course paper, Y. Kumar and G. Sahoo, *Analysis of Parametric & Non Parametric Classifiers for Classification Technique using WEKA*, International Journal of Information Technology and Computer Science, 2012 (figure 1 and section I). The standard definition and the notes on where the paper's lists differ from it are added.
