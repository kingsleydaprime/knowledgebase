---
id: 187436d2-61b1-449f-a8c2-581915509757
---

# What is AI, actually

We hear AI and machine learning a lot, and people often use them as if they mean the same thing. They don't. So what is AI?

## What AI is
<!-- bite: 0bcbd5c7-8096-4820-a6c1-ffc9f3525317 -->

AI, short for artificial intelligence, simply means making a machine do things intelligently, the way a human would do them. Recognising a face, playing chess, translating a sentence, deciding whether an email is spam: when a person does these, we call it thinking. When a machine does them, we call it AI.

Notice that this says nothing about *how* the machine does it. A programmer could write every rule by hand. A chess program built from thousands of if/else rules, with no learning at all, still counts as AI. For decades, that is mostly what AI meant.

So AI is the thing we are trying to get a machine to do. Machine learning is one way of getting there, and the next bite shows where it sits.

## The nesting
<!-- bite: 07b8f085-f632-4018-8569-6f623f42b15d -->

![Three nested boxes: Artificial Intelligence, the broad goal, contains Machine Learning, learning patterns from data, which contains Deep Learning, learning with layered neural networks.](../images/ai-ml-dl-nesting.svg)

Take one job, spotting spam email, and watch it move through the three boxes.

- **AI** is the outer box: a machine acting intelligently, however it gets there. A spam filter built from hand-written rules ("if the subject says *you have won*, block it") is already AI.
- **Machine learning (ML)** is one way of doing AI. Instead of a person writing the rules, the machine works them out from examples. Show it thousands of emails already marked spam or not spam, and it learns what spam looks like. Classic ML, like linear regression and decision trees, lives here.
- **Deep learning (DL)** is one way of doing machine learning. It uses neural networks with many layers (that is the "deep"), each layer picking out more abstract patterns than the one before. LLMs, image recognition and most of the "AI" in today's news are deep learning.

## Why the distinction matters practically
<!-- bite: 115023a0-6d3e-43fd-bb97-31f3e76e9e39 -->

When someone says "we should use AI for this," the actual decision space is much bigger than "use an LLM." A rules-based system might be the right call if the logic is genuinely well-understood and doesn't need to be learned from data (see [[ai-engineering/01-the-ai-engineer-role|choosing-the-right-ai-tool]]). A small classic-ML model (logistic regression, gradient-boosted trees) might beat a deep learning model on structured/tabular data, train in seconds instead of hours, and be far more interpretable. Deep learning — and LLMs specifically — earn their cost when the problem involves unstructured data (text, images, audio) or patterns too complex to hand-specify.

## Narrow vs general AI
<!-- bite: 64e64e4a-e734-4a04-bdc8-3beb401a9479 -->

- **Narrow AI** (aka weak AI): built for one task or a bounded family of tasks — a spam filter, a recommendation system, an LLM answering questions. Everything that exists today, including LLMs, is narrow AI, regardless of how general-purpose it feels in conversation.
- **General AI** (AGI): a system with human-level, general-purpose reasoning across arbitrary domains, without task-specific training. This doesn't exist yet — it's a research goal and a frequent source of hype-vs-reality confusion, since LLMs can *feel* general because language itself is general-purpose, without the underlying system actually reasoning the way a general intelligence would.

## How a model "learns" at the highest level
<!-- bite: 30a28128-8150-4356-9d5a-5566cedb858f -->

Regardless of whether it's classic ML or deep learning: you give the system a large number of (input, correct output) examples, it makes a guess, you measure how wrong the guess was (the **loss**), and you nudge the model's internal numbers (**parameters**) in the direction that would have made the guess less wrong. Repeat this millions of times and the parameters converge toward something that generalizes to inputs it's never seen. This is covered mechanically in [[machine-learning/01-foundations-of-ml/02-what-is-a-model|what-is-a-model]] and [[machine-learning/07-linear-algebra-calculus-and-optimisation/03-optimization|optimization]] — this note is just the map of where that fits in the bigger picture.

## Gotchas
<!-- bite: 15c5208f-9fe6-4da9-aa81-4f4511d60560 -->

- Calling something "AI" says nothing about *how* it works — always ask "is this a hand-coded system, classic ML, or deep learning?" before reasoning about its behavior, cost, or failure modes, since those differ enormously between the three.
- "The AI understands X" is a loose shorthand almost everyone uses (this note included, elsewhere) — worth remembering that what's actually happening is closer to "the model's learned parameters produce outputs that correlate well with X," not literal understanding in the human sense. This matters for calibrating trust in model output.

## Check your understanding
<!-- bite: 85c5ee68-00fe-4c2f-a489-633a704118f3 -->

Try each one before you open the answer.

1. <!-- q: gap id="994f1705" answers="machine learning|ml;deep learning|dl" -->
   Fill in the gaps. AI means making a machine act intelligently. ___ is one way to get there, by learning patterns from data. ___ is one way to do that, using layered neural networks.

   <details><summary>Answer</summary>

   Machine learning, then deep learning. They sit inside each other: deep learning is inside machine learning, and machine learning is inside AI.

   </details>

2. <!-- q: mcq id="26b084ba" -->
   A chess engine plays using only if/else rules a programmer wrote by hand. It learns nothing from data. What is it?

   - [x] AI, but not machine learning
   - [ ] Machine learning, but not deep learning
   - [ ] Deep learning
   - [ ] Not AI at all

   <details><summary>Answer</summary>

   AI, but not machine learning. AI is about what the machine does, not how it does it. A hand-written rules system still counts as AI in the classical sense, but nothing was learned from data, so it isn't ML.

   </details>

3. <!-- q: mcq id="d2d03d96" -->
   Which kind of AI exists today, including LLMs?

   - [x] Narrow AI
   - [ ] General AI (AGI)

   <details><summary>Answer</summary>

   Narrow AI. Everything that exists today is built for one task or a bounded family of tasks. LLMs feel general because language is general-purpose, but AGI is still a research goal.

   </details>

4. <!-- q: gap id="09c749fd" answers="loss;parameters|parameter|weights" -->
   Fill in the gaps. The model makes a guess, we measure how wrong it was (the ___), and we nudge the model's internal numbers (the ___) so the next guess is less wrong.

   <details><summary>Answer</summary>

   Loss, then parameters. Repeat that millions of times and the parameters settle on values that work for inputs the model has never seen.

   </details>

5. <!-- q: open id="86536574" -->
   Someone says "let's use AI for this". Why is it worth asking whether they mean a rules system, classic ML or deep learning?

   <details><summary>Answer</summary>

   Because the three work differently, cost differently and fail differently. A rules system may be right when the logic is already well understood. A small classic ML model can beat deep learning on tabular data, train in seconds and be easier to explain. Deep learning earns its cost on unstructured data like text, images and audio.

   </details>

## Before moving on
<!-- bite: 4be9165e-4505-4aca-b7ff-078ca6c8c858 -->

You now know that machine learning means learning from examples, and that what it learns is called a model. **Next:** [[machine-learning/01-foundations-of-ml/02-what-is-a-model|What Is a Model]] opens one up, so you can see the numbers inside it.

## Related
<!-- bite: 0b7335a4-e942-4f75-b338-6ce572cf4eb9 -->
- [[machine-learning/01-foundations-of-ml/02-what-is-a-model|what-is-a-model]]
- [[ai-engineering/02-how-llms-work/index|llms]]
- [[ai-engineering/03-the-model-landscape|other-model-types]]
- [[ai-engineering/01-the-ai-engineer-role|choosing-the-right-ai-tool]]
