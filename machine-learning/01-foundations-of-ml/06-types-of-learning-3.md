---
id: f7ae935d-0c4a-427d-b172-c3a2345d0e87
---

# Types of Learning 3: Semi-Supervised and Self-Supervised Learning

Between "all the answers" and "no answers" there is a middle ground. Two words you'll hear for it are semi-supervised and self-supervised. But what are they?

## Before you start
<!-- bite: c85e45f1-17b3-477b-ae24-3f80cb34e069 -->

You should know supervised and unsupervised learning from [[machine-learning/01-foundations-of-ml/04-types-of-learning-1|Types of Learning 1]] and [[machine-learning/01-foundations-of-ml/05-types-of-learning-2|Types of Learning 2]].

After this lesson you will be able to:

- explain semi-supervised learning and run two rounds of self-training by hand;
- explain self-supervised learning and turn a sentence into training examples by hand;
- say how these two differ from each other and from supervised and unsupervised learning.

## What semi-supervised learning is
<!-- bite: 914a3fd1-7fc1-468b-98a9-8075a416ad36 -->

Remember the question from [[machine-learning/01-foundations-of-ml/04-types-of-learning-1|Types of Learning 1]]: **what does your data come with?** Supervised learning has every answer. Unsupervised learning has none. Real life is usually somewhere in between.

Neither type in this lesson is in my class notes, but you'll hear both all the time. One of them is how chatbots like ChatGPT and Claude learned language. Let's start with the first: semi-supervised learning. But what is that?

Semi-supervised learning is for when **a few** examples have answers and **many** don't. It uses the few to work out answers for the many.

## Think of it like this: semi-supervised
<!-- bite: 5154f64d-5d96-4f09-a855-a8b2cdcd8bc0 -->

You start at a new school and the teacher tells you the names of just 4 of your 40 classmates. By the end of the week you know far more than 4, because you watch: whoever sits with Tunde in class is probably in Tunde's study group, whoever the teacher calls "Ada" after you've heard it twice is surely Ada. You start from the few you're sure of, and use them to work out the rest.

Semi-supervised learning works like that: start from a few labelled examples, then carefully label more and more of the rest.

**Where the picture stops working.** You can ask a classmate "are you Ada?" and correct yourself. The model can't. If it makes a wrong guess early, it may keep building on it, which is the big danger of this method.

## Why semi-supervised is needed: labels are slow
<!-- bite: b76d3e14-7ac3-48b4-a07f-a62d3b3b95e2 -->

Mama Put's ordering app lets customers write reviews. After a month there are **2,000 reviews**. She'd like to know which ones are complaints, so she can fix problems fast. But reading and labelling 2,000 reviews herself would take days.

She has time to label **20**. That's far too few for ordinary supervised learning to learn well. But the other 1,980 aren't useless: they show what real reviews look like, even without labels.

Semi-supervised learning uses both: **the 20 labelled reviews to start, and the 1,980 unlabelled ones to learn more**. The simplest way to do it is called **self-training**. But how does it work?

## How self-training works
<!-- bite: 4d24661b-d99e-4135-b456-cef438348861 -->

Self-training repeats three steps:

1. **Train** a model on the examples that have labels.
2. **Predict** the unlabelled examples, and keep only the predictions the model is **sure** about. These guessed labels are called **pseudo-labels** ("pseudo" means "not real").
3. **Add** those pseudo-labelled examples to the labelled ones, and go back to step 1.

It stops when nothing new is sure enough, or after a set number of rounds. The trick is step 2's "sure": you only keep guesses far from the line between the classes, where a mistake is unlikely.

The next two bites run it by hand on a tiny example.

## Self-training by hand: the reviews
<!-- bite: 9978ee38-1fb8-4a9f-abe4-47cdcbc6b0d3 -->

To keep the numbers small, each review is described by **one feature: how many happy words it has** ("sweet", "fast", "delicious"…).

Four reviews are labelled:

| happy words | label |
|---|---|
| 0 | complaint |
| 1 | complaint |
| 4 | praise |
| 5 | praise |

## Round 1: train, then keep the sure guesses
<!-- bite: 674e369a-140a-4ca1-9381-fed8f07b1e0e -->

Remember the four labelled reviews: 0 and 1 happy words are complaints, 4 and 5 are praise.

Seven are not: they have **0, 1, 2, 3, 4, 5 and 5** happy words.

**Train.** Our model is simple: find the average of each class, and put the dividing line halfway between them. Complaints average $(0 + 1) \div 2 = 0.5$. Praise averages $(4 + 5) \div 2 = 4.5$. The line is at $(0.5 + 4.5) \div 2 = 2.5$. Below it means complaint, above it means praise.

**Predict, and keep the sure ones.** We say a guess is "sure" if the review is at least 1.5 away from the line. So 0, 1 (complaint) and 4, 5, 5 (praise) are sure. The reviews with 2 and 3 happy words are only 0.5 from the line: too close to call. We leave them.

Before the next bite: once those five pseudo-labels are added, where do you think the line moves?

## Self-training by hand: round 2
<!-- bite: 882b724f-7782-441e-9b3d-c0fe7e006836 -->

**Add and train again.** Now complaints are 0, 1, 0, 1, with average $2 \div 4 = 0.5$. Praise is 4, 5, 4, 5, 5, with average $23 \div 5 = 4.6$. The line moves to $(0.5 + 4.6) \div 2 = 2.55$.

**Predict.** The review with 2 happy words is below 2.55: complaint. The one with 3 is above: praise. Every review now has a label, and only 4 of the 11 were labelled by a person.

![Two number lines from 0 to 5 happy words. Round 1: four squares labelled by a person (red complaints at 0 and 1, green praise at 4 and 5), seven grey unlabelled circles, and a dashed line at 2.5. Round 2: the sure guesses at 0, 1, 4, 5 and 5 are now filled red or green as pseudo-labels, 2 and 3 are still grey, and the dashed line has moved to 2.55.](../images/ml-self-training.svg)

Look at round 2 in the picture: the filled circles are the model's own guesses, now treated as if they were labels. The line moved only a little, which is good: the sure guesses agreed with what the person labelled. But what if they hadn't?

## The danger: wrong guesses spread
<!-- bite: 6aa34519-7ca0-40be-bbec-a43f5d4aafce -->

Then things go wrong. Self-training trusts its own guesses. If an early pseudo-label is wrong, the next model learns from that mistake, makes more like it, and the error spreads. This is called **confirmation bias**: the model keeps confirming what it already believed.

## Three habits that keep self-training safe
<!-- bite: d4219096-0a4b-47a9-ba28-c577eb371af4 -->

Three habits keep it safe:

1. **Only keep sure guesses**, as we did with the 1.5 rule. A stricter rule adds fewer labels but makes fewer mistakes.
2. **Check a few by hand.** Mama Put reads 10 of the pseudo-labelled reviews. If several are wrong, the method isn't working for her data.
3. **Keep a test set of real labels** that the model never trains on, and compare the semi-supervised model with one trained on the 20 labels alone. If it isn't better, don't use it.

scikit-learn has this method built in, called `SelfTrainingClassifier`. You'll use it on Mama Put's reviews in section 10, once you've seen how text becomes numbers.

That's semi-supervised: a few answers go far. Now, what if there are **no** answers at all, and you still want to learn something that works like supervised learning?

## What self-supervised learning is
<!-- bite: 8f4fa880-ffdf-4657-9f04-1233c821551f -->

That's the second word: **self-supervised learning**. But what is that? It's learning where the answers come from the data itself. The model hides part of each example from itself, then tries to predict the hidden part. The hidden part is the answer, and it was there all along, so nobody has to write any labels.

That one idea is how large language models (the LLMs behind chatbots) are trained first: "predict the next word" is a label the text provides for free. It is what let models learn from billions of pages of internet text that nobody labelled. [[ai-engineering/02-how-llms-work/index|How LLMs work]] follows that story further.

## Think of it like this: self-supervised
<!-- bite: f5181393-8930-4bba-a6ff-2ec483228726 -->

Remember the reading tests where a sentence has a gap: "Mama Put sells the best ___ in Yaba"? You fill the gap from the words around it. Nobody needs to give you a separate answer sheet: cover any word in any book, and the book itself knows the answer.

A self-supervised model plays that game millions of times. To get good at it, it has to learn what words mean and how sentences work.

**Where the picture stops working.** You fill gaps because you already understand the sentence. The model works the other way round: it doesn't understand at first, and becomes useful *because* it practised filling gaps on a huge amount of text.

## Self-supervised by hand: one sentence, seven examples
<!-- bite: 920638eb-183b-4537-9a5b-2ec72021fd5d -->

Take one sentence that nobody has labelled: **"Mama Put sells the best jollof in Yaba"**. It has 8 words.

Hide every word in turn, using only the words before it, and each one becomes an input with an answer:

![One sentence, Mama Put sells the best jollof in Yaba, turned into seven training examples. Mama gives Put. Mama Put gives sells. Mama Put sells gives the. Mama Put sells the gives best. Mama Put sells the best gives jollof. Mama Put sells the best jollof gives in. Mama Put sells the best jollof in gives Yaba.](../images/ml-next-word.svg)

## Counting the free examples
<!-- bite: 0ed4e5b8-4030-4231-84af-df65e220c4f0 -->

An 8-word sentence gives $8 - 1 = 7$ examples, because the first word has nothing before it to predict from. A page of 400 words gives 399. The internet gives billions, and it cost nobody any labelling.

Look at what each example is: an input and the right output. That's a **supervised** problem, made from **unlabelled** data. That's exactly why it's called *self*-supervised.

## Other ways to hide part of the data
<!-- bite: 17937c79-2bcb-4a05-ba9a-dc359f4b4164 -->

"Predict the next word" is one way. There are others, and they all hide something the data already knows:

1. **Fill the gap.** Hide a word in the middle: "Mama Put sells the [gap] jollof" → "best". This is how the BERT family of models learned.
2. **Cover part of a picture.** Hide a square of a photo of a plate of rice and ask the model to draw what was there.
3. **Spot the same thing twice.** Take one food photo, crop it two different ways, and teach the model that the two crops are the same plate while crops of other photos are not. This is called **contrastive learning**.

## Why self-supervised learning matters so much
<!-- bite: 73438948-336e-4ab0-bfa6-3d30b724dd3a -->

Training on hidden parts is never the final goal. Nobody needs a model that just finishes sentences about Mama Put. The point is what the model **learns on the way**: to fill gaps well, it must learn what words and pictures mean.

So the usual recipe has two stages:

1. **Pretraining (self-supervised).** Learn from a mountain of unlabelled data. This is expensive and is done once, by big labs.
2. **Fine-tuning (supervised).** Take that pretrained model and teach it your task with a **small** labelled set, like Mama Put's 20 labelled reviews.

Notice how this ties back to semi-supervised learning: both are ways of getting a good model with only a few labels. Self-supervised pretraining is just the most powerful way found so far. You'll do the fine-tuning step yourself in [[machine-learning/12-building-and-fine-tuning/03-fine-tuning|Fine-Tuning]].

## Telling the four types apart so far
<!-- bite: f9b8f0e0-3e79-4319-9611-4dc86de413b9 -->

Here's the comparison to memorise, now that you've seen each one.

| type | what the data comes with | Mama Put example |
|---|---|---|
| supervised | every example has its answer | predict plates sold, from two years of her notebook |
| unsupervised | no answers | find her kinds of customers |
| semi-supervised | a few answers, many without | sort 2,000 reviews when she labelled 20 |
| self-supervised | no answers, but you hide part and predict it | learn how review sentences work from the text alone |

One type is left, and it's different from all four: it doesn't learn from a table of examples at all.

## Check your understanding
<!-- bite: d8192653-26f9-4830-9101-9e77316ead02 -->

Try each one before you open the answer.

1. <!-- q: mcq id="0ae3f151" -->
   A hospital has 50,000 X-rays, but doctors have only had time to mark 300 of them as healthy or not. Which type of learning makes best use of all 50,000?

   - [ ] Supervised learning on the 300
   - [x] Semi-supervised learning
   - [ ] Reinforcement learning

   <details><summary>Answer</summary>

   Semi-supervised learning. It starts from the 300 labelled X-rays and uses the 49,700 unlabelled ones too, for example by self-training.

   </details>

2. <!-- q: exact id="4b25f0ff" answer="5" accept="five" -->
   A self-training model's dividing line is at 3.0, and a guess is kept only if the example is at least 1.0 away from the line. The unlabelled examples are at 0.5, 1.5, 2.5, 3.2, 4.0, 4.5 and 6.0. How many get a pseudo-label this round?

   <details><summary>Answer</summary>

   5. The distances from 3.0 are 2.5, 1.5, 0.5, 0.2, 1.0, 1.5 and 3.0. Only 2.5 and 3.2 are closer than 1.0, so the other five are kept.

   </details>

3. <!-- q: exact id="bb6a2b7b" answer="9" accept="nine" -->
   How many next-word training examples does the sentence "Buy two plates of rice and one bottle of water" give, if each example is the words so far followed by the next word?

   <details><summary>Answer</summary>

   9. The sentence has 10 words, and every word except the first can be predicted from the words before it: $10 - 1 = 9$.

   </details>

4. <!-- q: mcq id="06cd4b7c" -->
   Why is "predict the next word" called *self*-supervised rather than unsupervised?

   - [x] Because it turns unlabelled text into input/answer pairs, so it learns like supervised learning with answers taken from the data itself
   - [ ] Because a person checks every prediction
   - [ ] Because it groups words into clusters

   <details><summary>Answer</summary>

   It makes its own labels: each hidden word is the answer, and it was in the text already. Unsupervised learning has no answers to predict at all.

   </details>

5. <!-- q: open id="ae4eeb9c" -->
   What is the main danger of self-training, and name two ways to guard against it?

   <details><summary>Answer</summary>

   Wrong pseudo-labels spread: the model trains on its own mistakes, makes more of them, and keeps confirming what it believed (confirmation bias). Guards: only keep guesses the model is very sure of; check a sample of pseudo-labels by hand; and compare against a model trained on the real labels alone, using a test set of real labels the model never trains on.

   </details>

## Before moving on
<!-- bite: 9c80b9fa-ba65-4c59-a0b7-15d87b5743f1 -->

Semi-supervised learning starts from a few labels and labels the rest step by step, keeping only sure guesses (self-training). Self-supervised learning makes its own labels by hiding part of each example and predicting it; it's how large models are pretrained before being fine-tuned with a few labels.

**Next:** [[machine-learning/01-foundations-of-ml/07-types-of-learning-4|Types of Learning 4: Reinforcement Learning]]. All four types so far learn from a table of examples. The last type learns by doing things and seeing what happens.

## Related
<!-- bite: c4fa29b2-d782-48a5-b119-cf2970da23d9 -->

- [[ai-engineering/02-how-llms-work/index|How LLMs Work]]: next-word pretraining at full size
- [[machine-learning/12-building-and-fine-tuning/03-fine-tuning|Fine-Tuning]]: the second stage of the recipe
- [[machine-learning/01-foundations-of-ml/05-types-of-learning-2|Types of Learning 2]]: unsupervised learning, for comparison

## About this lesson
<!-- bite: 9f809324-954e-4ef0-9e91-0d6b41acc772 -->

**Level:** Beginner. Part 3 of 4 on the types of learning. **Covers:** semi-supervised learning with two rounds of self-training worked by hand, pseudo-labels and confirmation bias, self-supervised learning with next-word examples made by hand, other ways to hide data, and pretraining then fine-tuning. **Source:** neither type is in the SSG 535 class notes; this lesson was written so they get the same depth as the types the notes cover. The numbers in the self-training rounds and the next-word count are checked by `scripts/diagrams/ml_foundations.py`.
