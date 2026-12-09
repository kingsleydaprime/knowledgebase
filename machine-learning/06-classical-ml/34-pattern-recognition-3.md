---
id: 3e489580-f783-4a9a-97dd-01bc720cb1e4
---

# Pattern Recognition 3: Structural and Neural Models

Besides statistical models, a pattern can be described by parts and rules (a structural model) or learned by a neural network.

## Before you start
<!-- bite: b5c13c9f-ff7b-4961-8bf7-b659deb13426 -->

Read [[machine-learning/06-classical-ml/33-pattern-recognition-2|Pattern Recognition 2]] first.

After this lesson you will be able to:

1. describe structural and neural-network models, with the advantages and disadvantages of each;
2. compare them with statistical models;
3. choose a kind of model for a described problem.

## What structural and neural models are
<!-- bite: 545a26bb-4f89-442d-be7b-fa9ba42298f3 -->

Pattern Recognition 2 met the first kind of model, statistical. The other two work very differently. A structural model describes a pattern as simple parts and the rules joining them, like a grammar. A neural network learns the pattern by itself from many examples.

Next: structural models, then neural networks, then how to choose between all three.

## Model 2: structural models
<!-- bite: cde3edd5-7c3e-464e-b3d1-b455e7088870 -->

Your notes describe structural models, also called **syntactic** models, as representing patterns using symbols and relationships, similar to grammar rules.

Instead of numbers, a structural model breaks a pattern into simple parts, called **primitives**, and describes how they fit together. A house in a drawing might be: *a triangle above a square, sharing its top edge*. A handwritten letter A: *two slanted strokes meeting at the top, joined by a horizontal stroke in the middle*. Recognising a pattern means checking whether the parts and their relationships match the rule, much as a grammar checks whether a sentence is well formed.

## Seeing a pattern as parts
<!-- bite: 5138af55-7617-490e-9856-beb435a83d6c -->

![A structural model sees a pattern as parts and how they fit. The letter A is three primitives, two slanted strokes and one flat stroke, with rules: the slanted strokes meet at the top, and the flat stroke joins them in the middle. A house is a triangle above a square, sharing its top edge. Recognising means finding the parts and checking the rules](../images/sweep-pr-structural.svg)

The letter A as three strokes and two rules, and the house as a triangle on a square. A structural model recognises the pattern by finding the parts and checking the rules.

## Structural models: advantages and disadvantages
<!-- bite: ad85724c-4607-4b00-b1d8-7d2921b7b4f2 -->

Here's what your notes say structural models are good and bad at.

**Advantages:**

1. Good for complex patterns with a clear structure, such as characters, chemical diagrams or circuit drawings.
2. They can represent relationships between pattern components, which a list of numbers can't.

**Disadvantages:**

1. They are computationally complex.
2. The grammar rules are difficult to design.

## Model 3: neural network models
<!-- bite: 5704a724-164c-4e14-9db9-f28c8ef4db68 -->

Your notes describe neural network models as imitating the human brain and learning patterns automatically. You don't write any rules or choose a distribution; the network adjusts its weights from many labelled examples until it gives the right outputs. [[machine-learning/08-deep-learning/01-neural-network-fundamentals-1|Neural Network Fundamentals 1]] covers how.

**Advantages** (from your notes):

1. High accuracy.
2. They can handle noisy and complex data, such as photos and speech.

**Disadvantages** (the notes are cut off here, so these are the standard ones):

1. They need a lot of training data and computing power.
2. They are hard to interpret: you can't easily say *why* the network made a decision.

## Choosing a kind of model
<!-- bite: a2ebdb00-2bc6-4127-921d-c2f3b2eb91dd -->

Put the three side by side:

| | Statistical | Structural | Neural |
|---|---|---|---|
| Describes a pattern as | numbers and probabilities | parts and rules | learned weights |
| Best when | the data's distribution is known | the pattern has clear parts | data is plentiful, noisy and complex |
| Main weakness | wrong assumptions hurt it | rules are hard to write | needs lots of data; hard to explain |

So: sorting mangoes by a few measured features, start statistical. Reading circuit diagrams, structural. Recognising faces in photos, neural.

## Seeing the three models side by side
<!-- bite: 188edc56-e4e6-4d87-aa5f-126f896a8e31 -->

![One handwritten letter A, described three ways. Statistical: a few measured numbers, such as height, width and number of strokes, compared with each class's typical values. Structural: parts and rules, two slanted strokes meeting at the top joined by a flat one. Neural: the raw pixels go into a network whose learned weights output A; nobody writes the rules](../images/sweep-pr-three-models.svg)

One handwritten A, described three ways: measured numbers (statistical), parts and rules (structural), and pixels through learned weights (neural).

## Terms used in this lesson
<!-- bite: 28a17c81-2c00-4f41-ae4f-6adb04245c1d -->

1. **Structural model**: This is also known as a **syntactic model**. It represents a pattern as simple parts (primitives) and the rules joining them, like a grammar.
2. **Primitive**: This is one of the simple parts a structural model builds a pattern from, such as a straight stroke.
3. **Neural network model**: This is a model that imitates the brain and learns patterns automatically by adjusting weights from examples.

## Common pitfalls and traps
<!-- bite: 6ce28859-1359-48ef-90cb-9a2387581442 -->

- **Thinking structural means "uses a tree".** It means describing a pattern as parts and rules, like a grammar.
- **Reaching for a neural network every time.** It needs lots of data and is hard to explain. With little data and a known distribution, a statistical model is often the better choice.

## Check your understanding
<!-- bite: 5ac4c1f1-9814-4d48-a783-d205b949547a -->

Try each one before you open the answer.

1. <!-- q: gap id="089ce0e1" answers="syntactic;grammar|grammar rules" -->
   Structural models are also called ___ models, because they describe patterns with symbols and relationships, like ___.

   <details><summary>Answer</summary>

   Syntactic models, like grammar rules.

   </details>

2. <!-- q: open id="789890d1" -->
   A company wants to read handwritten postcodes on envelopes. Another wants to sort oranges into three sizes by weight and diameter. Which kind of pattern-recognition model would you suggest for each, and why?

   <details><summary>Answer</summary>

   Handwritten postcodes: a neural network model. Handwriting is noisy and varies a lot between people, and there's plenty of example data, which is where neural models do well (a structural model describing each digit's strokes would also be a reasonable answer). Oranges: a statistical model, such as nearest mean or naive Bayes. There are only two clean numeric features, and their distribution for each size is easy to estimate.

   </details>

3. <!-- q: mcq id="8368eae5" -->
   Which kind of model learns its own features automatically, given lots of examples?

   - [ ] Statistical
   - [ ] Structural
   - [x] Neural network

   <details><summary>Answer</summary>

   Neural network. A statistical model needs features chosen for it and assumes a distribution; a structural model needs its primitives and rules designed by hand.

   </details>

## Before moving on
<!-- bite: 0848c020-ef7e-4040-89db-7db51d767f54 -->

You're done when you can describe the three kinds of model with their advantages and disadvantages, and choose one for a described problem.

Recap: statistical models use probability and are best when the distribution is known; structural models use parts and grammar-like rules; neural models learn automatically from lots of data.

**Next:** [[machine-learning/06-classical-ml/35-parametric-and-non-parametric-classifiers-1|Parametric and Non-Parametric Classifiers 1]] asks the question the nearest-mean classifier raised: what happens when you assume the wrong shape for your data?

## About this lesson
<!-- bite: 5103f06a-f304-4f53-a1f7-fd300d05643c -->

**Level:** introductory. Lesson 34 of the classical ML section, part 3 of 3 on pattern recognition. It covers structural and neural-network models with their advantages and disadvantages, and choosing a kind of model. Split from the longer lesson on 2026-12-04, so each part fits one sitting.

**Source:** University of Lagos SSG 518 class notes, *Pattern Recognition* (07/02/26: the structural and neural models with their advantages and disadvantages). The notes' list of neural-network disadvantages is cut off on the page, so the two given are the standard ones and labelled as such.
