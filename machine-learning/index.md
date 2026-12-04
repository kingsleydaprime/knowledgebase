# Machine Learning

## What machine learning is

**Machine learning is getting a computer to learn a task from examples instead of following rules a programmer wrote by hand.** To spot spam the old way, you write rules like "if it says 'you've won', it's spam", and spammers learn to dodge them. With machine learning, you show the computer thousands of emails already labelled spam or not spam, and it works out the patterns itself. What it learns is called a **model**.

This subject teaches you to **build, train and ship models as production software**, which is the ML engineer's job. roadmap.sh splits this role's body of knowledge across two roadmaps, and this track covers both — they're genuinely different disciplines under one role:

- **ML / modeling** ([`machine-learning`](https://roadmap.sh/machine-learning)) — the models themselves: the algorithm zoo, deep learning, evaluation. Sections 01–12.
- **MLOps / operations** ([`mlops`](https://roadmap.sh/mlops)) — running models in production: deployment, monitoring, pipelines, retraining. Essentially "DevOps for ML." Section 13.

Contrast the siblings: the [[data-science/index|Data Scientist]] uses models to *find answers* (and may touch neither production nor operations); the [[ai-engineering/index|AI Engineer]] builds on *pre-trained* models without training their own. The ML Engineer owns the model **and** ships it.

## What you'll build

This subject is both theory and practice. The theory (worked calculations, diagrams, exam questions for SSG 535) stays in every lesson, and you also build real projects, a step at a time. The first is **Mama Put ML**: the models behind the same roadside food seller whose backend the [[backend/frameworks/net-http/index|framework subjects]] build. Later sections add projects of their own (photos, text and a game-playing agent are planned). Every morning Mama Put has to decide how many plates of jollof to cook. Too few and customers go home hungry; too many and food is wasted.

It starts in section 01 with two years of her daily sales and a first model that predicts tomorrow's plates. By the end it's a model running as a service her ordering app can ask every morning, with tracking, monitoring and retraining (section 13). On the way, each section adds what it teaches: cleaner data and better features, classic models compared fairly, a neural network, and models for her customers' reviews and her menu photos.

Every project lesson opens with **where we stopped**, walks through numbered **steps** you carry out on your own computer, and ends with **your project so far** and a **"Done when"** check. You write the code yourself; only the data comes ready-made, and you can [[machine-learning/data/README|download it]].

Section 01 is built this way now. The later sections are being converted to the same shape, section by section.

## Three subjects, three jobs

Data science, machine learning and AI engineering used to be one subject called "AI & ML". They are three jobs that share some basics, so each is its own subject now.

| Subject | The question it answers | What you produce | Do you train models? |
|---|---|---|---|
| [[data-science/index\|Data Science]] | "What does the data tell us?" | an answer or insight, often a report | sometimes, mostly simpler models |
| [[machine-learning/index\|Machine Learning]] | "How do we build a model and run it reliably in a real product?" | a trained model running as software | **yes** |
| [[ai-engineering/index\|AI Engineering]] | "How do we build a product on top of models others have trained?" | an app that uses models like Claude or GPT | **no**, you use existing ones |

## Reading order

Start at section 01 and go in order. Each section uses only what came before it, and each lesson ends by saying why you need the next one. Each maths section sits just before the first section that needs it: probability and statistics before model evaluation and the classic models (R² is built on variance, naive Bayes on Bayes' theorem), and linear algebra and calculus before deep learning (a neural network is matrix multiplications, trained with the chain rule). Model evaluation comes before the classic models, because they lean on it: pruning a decision tree needs over-fitting, linear regression is scored with MSE, and comparing classifiers needs the confusion matrix.

**Modeling half:**

1. [[machine-learning/01-foundations-of-ml/index|01 — Foundations of ML]] — **[Beginner]** — what AI and a model are, how a model differs from an algorithm, the five types of learning, setting up your computer, and your first models with scikit-learn (the Mama Put project starts here)
2. [[machine-learning/02-python-and-data-tools/index|02 — Python and Data Tools]] — **[Beginner → Intermediate]** — NumPy arrays, pandas tables and charts, typed out and run
3. [[machine-learning/03-working-with-data/index|03 — Working with Data]] — **[Intermediate]** — cleaning, feature engineering and scaling, train/validation/test splits (data is where most ML work actually happens)
4. [[machine-learning/04-probability-and-statistics/index|04 — Probability and Statistics]] — **[Beginner → Intermediate]** — distributions, mean and variance, and Bayes' theorem, the maths the classic models need
5. [[machine-learning/05-model-evaluation/index|05 — Model Evaluation]] — **[Intermediate]** — the confusion matrix and classification metrics, regression metrics, overfitting, cross-validation and tuning
6. [[machine-learning/06-classical-ml/index|06 — Classical ML]] — **[Intermediate]** — the classic models, one topic at a time: KNN (four parts), distance measures, LVQ (two parts), decision trees (in eight parts), naive Bayes (four parts, with a spam filter built by hand), Bayesian networks, linear models, kernel machines, clustering (three parts), PCA, inductive logic programming and pattern recognition
7. [[machine-learning/07-linear-algebra-calculus-and-optimisation/index|07 — Linear Algebra, Calculus and Optimisation]] — **[Beginner → Intermediate]** — vectors and matrices, derivatives and the chain rule, and gradient descent, the maths deep learning needs
8. [[machine-learning/08-deep-learning/index|08 — Deep Learning]] — **[Intermediate → Advanced]** — neural network fundamentals (perceptron/MLP, backprop, activations, losses) and a real PyTorch training loop
9. [[machine-learning/09-computer-vision/index|09 — Computer Vision]] — **[Intermediate]** — CNNs, image data and augmentation, transfer learning
10. [[machine-learning/10-sequence-models-and-nlp/index|10 — Sequence Models & NLP]] — **[Advanced]** — NLP and embeddings (text as numbers), RNN/LSTM/GRU, transformers and attention
11. [[machine-learning/11-other-architectures/index|11 — Other Architectures]] — **[Advanced]** — autoencoders and GANs, recommendation systems, reinforcement learning, self-organising systems (SSG 518), and rational decision making (SSG 518)
12. [[machine-learning/12-building-and-fine-tuning/index|12 — Building & Fine-Tuning]] — **[Advanced]** — designing an architecture, training from scratch vs fine-tuning, and explainability (SHAP/LIME)

**Operations half:**

13. [[machine-learning/13-mlops/index|13 — MLOps]] — **[Advanced]** — the ML lifecycle in production: experiment tracking, data pipelines, serving, drift monitoring, edge AI — cross-linking the [[devops/index|DevOps domain]] for the shared infrastructure

## Test yourself

- [[machine-learning/mock-exam-1|Mock Exam 1: SSG 535, 2025/2026]]: the real exam, solved. Six questions, answer any four, 2 hours.
- [[machine-learning/mock-exam-2|Mock Exam 2]]: a second paper in the same format, with new questions: the Gini Index, naive Bayes, KNN with scaling, three-class metrics and ROC, K-means, and cross-validation.
- [[machine-learning/mock-exam-3|Mock Exam 3]]: a third paper in the same format, on the topics the first two left out: Bayesian networks, pattern recognition, parametric and non-parametric classifiers, kernels and SVMs, LVQ and PCA, ILP and logistic regression.
- [[machine-learning/mock-exam-4|Mock Exam 4]]: the last paper, mixing the whole course, with section 11 too: information gain and ensembles, regression metrics and log loss, a SOM step, rational decision making, the kinds of learning, RL and recommenders.
- [[machine-learning/question-bank|Machine Learning Question Bank]]: extra practice for every section, including every SSG 535 practice and exam question, with worked solutions. No timer, no points.
- Checkpoints after sections 04, 05 and 08 (the ones ending nearest 25%, 50% and 75% of the lessons) come as those sections are rebuilt.

## Where the content comes from

The original flat `ml-engineering`/`computer-vision`/`building-your-own-models` content was re-homed into this reading order (nothing dropped), and the roadmap.sh gaps filled in this pass. It's mostly `[reference]` — solid conceptual coverage with real scikit-learn/PyTorch code, but the reps are *doing*: train the models, run the experiments, ship one. Where MLOps meets infrastructure, it cross-links [[devops/index|DevOps]] rather than re-explaining Docker/k8s/CI/CD/Terraform/Prometheus.

## Related

[[machine-learning/04-probability-and-statistics/index|Probability and Statistics]] and [[machine-learning/07-linear-algebra-calculus-and-optimisation/index|Linear Algebra, Calculus and Optimisation]] — the maths these models are built on

- [[devops/index|DevOps]] — the operational tooling the MLOps section builds on
- [[data-science/index|Data Science]] · [[ai-engineering/index|AI Engineering]] — the two sibling subjects

[[machine-learning/projects|Projects]] · [[machine-learning/interview/index|Interview prep]]

[[machine-learning/question-bank|Question bank]] — practice for every section, with hidden solutions
