---
id: a147a866-7b0a-4849-ad06-05d16c40d74d
---

# Introduction to Machine Learning

**Machine learning is getting a computer to learn a task from examples instead of following rules a programmer wrote by hand, and this subject teaches you to build, train and ship those learned models as real software.**

## Before you start
<!-- bite: 44d62fca-f4cc-4334-8ef4-22fa614ce763 -->

No specialised preparation is needed before [[machine-learning/01-foundations-of-ml/01-what-is-ai|lesson 01]]. The first lessons are ideas: what AI and a model mean, and how a model differs from its method. Computer setup for coding arrives later inside the first section, so nothing needs installing here.

Before [[machine-learning/01-foundations-of-ml/01-what-is-ai|lesson 01]], picture any task learnable from examples, such as sorting messages or recognising a photo.

By the end of this lesson you can:

- say in your own words what machine learning is for in this subject;
- say how it differs from data science and building on pre-trained models;
- name the route, modelling first and operations last;
- say what you will have built, and what to have ready before [[machine-learning/01-foundations-of-ml/01-what-is-ai|lesson 01]].

## What machine learning is
<!-- bite: 5edafad9-4d54-46da-bb97-3014b12e359c -->

The subject exists because some patterns are easier to learn from examples than to write as rules. Given enough labelled cases, the computer works out a model — a rule with numbers learned from those cases — and can then be asked about cases it has never seen. Unlike the classical-AI subject, where knowledge is written down and searched, here knowledge arrives through training.

The job taught is the machine-learning engineer's: own the model and ship it. [[data-science/index|Data Science]] uses models to find answers and may never ship anything. [[ai-engineering/index|AI Engineering]] builds on pre-trained models without training its own. Here you train models yourself and must run them reliably, hence two halves: modelling, then operations.

## Think of it like this
<!-- bite: a361e59c-8250-4f81-bcb1-c72d9598b24a -->

Think of training an apprentice beside you rather than handing over a rule book for every case. You show many finished jobs, correct attempts, and gradually withdraw. Done well, the apprentice handles a new job of the same kind without narrated judgement.

Training a model has that shape. You supply examples and a way to judge attempts, and the method adjusts a rule-with-numbers until it handles new examples well.

The analogy stops at understanding. An apprentice can explain a judgement and refuse work outside their competence. A model is fitted numbers: it cannot explain itself, inherits example gaps and bias, and can fail confidently on unlike days. Hence data, fair unseen testing, overfitting and monitoring matter so much here.

## What you'll learn in this subject
<!-- bite: df8bf852-a53c-47bd-872d-84c259634afb -->

One growing case runs through the subject: Mama Put, a roadside food seller deciding each morning how many plates to cook.

Go in order. Maths sits just before its first need, and evaluation precedes the classic models. The first section is built around a project; later sections are being converted one by one, and photo, text and game projects are planned.

**Modelling half:**

- **01 Foundations of ML** — AI and models, model versus algorithm, types of learning, workspace setup, and first models.
- **02 Python and Data Tools** — arrays, tables and charts for modelling work.
- **03 Working with Data** — cleaning, feature engineering, scaling, and fair splits.
- **04 Probability and Statistics** — distributions, mean, variance, and Bayes' theorem.
- **05 Model Evaluation** — fair judging on unseen data, error measures, and tuning.
- **06 Classical ML** — classic models one topic at a time, from neighbours and trees to kernels, clustering and reduction.
- **07 Linear Algebra, Calculus and Optimisation** — vectors, matrices, gradients, and descent.
- **08 Deep Learning** — neural networks and a real training loop.
- **09 Computer Vision** — convolutional networks, augmentation, and transfer learning.
- **10 Sequence Models & NLP** — text as numbers, sequence models, transformers and attention.
- **11 Other Architectures** — autoencoders, generative models, recommenders, reinforcement learning, self-organising systems, rational decision making.
- **12 Building & Fine-Tuning** — architecture design, scratch versus fine-tuning, and explainability.

**Operations half:**

- **13 MLOps** — experiment tracking, pipelines, serving, drift monitoring, and edge AI.

By the end, Mama Put's model runs as a service her app can ask each morning, with tracking, monitoring and retraining. You will build tabular, image, text and sequence models, judging each fairly first.

## Check your understanding
<!-- bite: 00222572-ff47-4520-96d6-902478c4b220 -->

Try each one before you open the answer.

1. <!-- q: mcq id="de70e116" -->
   A program sorts incoming messages using patterns it worked out from thousands of already-labelled messages. Nobody wrote the sorting rules by hand. What is it doing?
   - [x] Machine learning: learning a model from examples
   - [ ] Classical search over a hand-written map
   - [ ] Building on a pre-trained model it did not train
   - [ ] Answering a statistical question in a report

   <details><summary>Answer</summary>

   Machine learning. The rules were learned from labelled examples, and the result is a model that can be asked about new messages.

   </details>

2. <!-- q: open id="1e341201" -->
   In your own words, why do data and fair evaluation come before the classic models?

   <details><summary>Answer</summary>

   Model answer: a model is only as good as its examples and test. Most modelling work is data preparation, and unseen cases stop memorisation looking like skill. Evaluation also supplies the classic models' measures.

   </details>

3. <!-- q: gap id="a93b92f6" answers="model" -->
   What a machine-learning method learns from examples — the rule with numbers it produces — is called a ___.

   <details><summary>Answer</summary>

   Model. The algorithm is the method that learns; the model is what it has learned.

   </details>

## Before moving on
<!-- bite: e6fe4229-9f80-4418-8039-8288fa5603f8 -->

This subject trains models from examples and ships them as dependable software: foundations and data, evaluation, classic models, deep learning, then production operations. Answering questions from data and building on pre-trained models are neighbouring jobs.

**Done when** you can summarise in your own words what machine learning is here, name the route to operations, and say what you will have built. Have ready before [[machine-learning/01-foundations-of-ml/01-what-is-ai|lesson 01]]: nothing installed, only a task you can imagine learning from examples.

**Next:** [[machine-learning/01-foundations-of-ml/01-what-is-ai|01 — What Is AI, Actually]] — what AI means, and where learning sits inside it.

## Related
<!-- bite: 8d20102b-ce0f-4aa8-9ae3-468bae0ca6a3 -->

- [[machine-learning/index|Machine Learning]] — the subject index, with reading order and the Mama Put thread.
- [[machine-learning/01-foundations-of-ml/01-what-is-ai|01 — What Is AI, Actually]] — lesson 01 of the first section, where AI and learning are placed properly.

## About this lesson
<!-- bite: 3516288f-7662-462d-894e-04a22ac858e5 -->

**Level:** Beginner at the start. **Covers:** what this subject is about, its two halves, the Mama Put thread, and thirteen sections. **Sources:** the Machine Learning index, its first section, and [[machine-learning/01-foundations-of-ml/01-what-is-ai|lesson 01]].
