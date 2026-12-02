---
id: 187436d2-61b1-449f-a8c2-581915509757
---

# What is AI, actually

We hear AI and machine learning a lot, and people often use them as if they mean the same thing. They don't. So what is AI?

## What AI is
<!-- bite: 0bcbd5c7-8096-4820-a6c1-ffc9f3525317 -->

AI, short for artificial intelligence, simply means making a machine do things intelligently, the way a human would do them. Recognising a face, playing chess, translating a sentence, deciding whether an email is spam: when a person does these, we call it thinking. When a machine does them, we call it AI.

![Two panels. On the left a person reads an email with the subject "You have won 5 million naira!" and answers Spam: when a person does it, we call it thinking. On the right a computer reads the same email and gives the same answer: when a machine does it, we call it AI. Same job, same answer. AI is about what the machine does, not how it does it.](../images/ai-same-job.svg)

Notice that this only talks about the job, not how the machine does it.

## AI says nothing about how
<!-- bite: 3d32a2ed-405a-43a0-a049-8d2e20c1a6f1 -->

A programmer could write every rule by hand. A chess program built from thousands of if/else rules, with no learning at all, still counts as AI. For decades, that is mostly what AI meant.

One more thing makes the word slippery: the bar keeps moving. A calculator adds faster than any person, but nobody calls it AI, because adding feels like following steps, not thinking. Chess programs were proudly called AI in the 1990s. Now chess on your phone feels ordinary. Once a machine does a job routinely, people tend to stop calling it AI.

So AI is the thing we are trying to get a machine to do. But how do you get it there? One way, the one this whole subject is about, is machine learning.

## What machine learning is
<!-- bite: 7b4da442-d55c-4e4c-8796-2b09d18e7771 -->

Machine learning, or ML, is one way of doing AI. Instead of a person writing the rules, the machine works them out from examples.

Go back to spam. You could write the filter's rules yourself: "if the subject says *you have won*, block it". That filter is AI, but nothing in it learned.

With machine learning, you show the machine thousands of emails already marked spam or not spam, and it works out for itself what spam looks like. Nobody types the rules in.

![Two ways to build a spam filter. On the left, hand-written rules: a person writes the rule "if the subject says you have won, block it", and the spam filter uses it. That is AI with no learning. On the right, machine learning: thousands of emails already marked spam or not spam go into the machine, the machine works the rule out itself, and the spam filter uses it. Same kind of rule; the difference is who wrote it.](../images/ai-rules-vs-learning.svg)

## What deep learning is
<!-- bite: 40ab36b3-9052-490f-a16a-a5679224116f -->

Another word always thrown around is deep learning. But what is that?

Deep learning, or DL, is one way of doing machine learning. It still learns from examples, but with a **neural network**: layers of small calculations stacked one on top of another, each building on the one before. That stack of layers is the "deep".

![A neural network reading the email "You have won 5 million naira! Click...". Columns of circles are joined by lines. Layer 1 picks up single words like "won" and "click", layer 2 picks up phrases like "you have won", layer 3 picks up the overall feel, "reads like a scam", and the answer circle says Spam. A bracket under the three layers says: the stack of layers is the "deep".](../images/ai-deep-layers.svg)

LLMs like ChatGPT, face unlock on your phone and most of the "AI" in today's news are deep learning.

## How the three sit together
<!-- bite: 07b8f085-f632-4018-8569-6f623f42b15d -->

So now we have three words, and they sit inside each other.

![Three nested boxes: Artificial Intelligence, a machine doing things intelligently however it gets there, contains Machine Learning, learning patterns from data, which contains Deep Learning, learning with layered neural networks.](../images/ai-ml-dl-nesting.svg)

Each box is one way of doing the box around it. All machine learning is AI, but not all AI is machine learning: the hand-written spam filter is AI with no learning in it. And that is why people mix the words up: a chatbot is deep learning, machine learning and AI all at once.

But if all three count as AI, does it matter which one you use? It matters a lot.

## Why the box matters
<!-- bite: 115023a0-6d3e-43fd-bb97-31f3e76e9e39 -->

When someone says "let's use AI for this", they haven't yet said which box. The box changes what it costs and how it fails. Here is the spam job done three ways.

1. **Hand-written rules.** Cheap, and you can read every rule. But a spammer writes "you have w0n" and slips past, and someone has to keep writing new rules forever.
2. **Machine learning.** Learn from thousands of marked emails and the filter picks up patterns nobody wrote down. Feed it new emails now and then, and it keeps up with the spammers. For a job like spam, a small ML model is often all you need. It learns in seconds and costs little to run.
3. **Deep learning.** Too much for plain spam. It earns its cost when the input is messy, like photos, sound or long pieces of text, where nobody could write the patterns down.

So the first question is never "should we use AI?" It is "which box does this job need?"

## Narrow vs general AI
<!-- bite: 64e64e4a-e734-4a04-bdc8-3beb401a9479 -->

Every AI that exists today is **narrow AI**, also called weak AI. It is built for one job, or a small family of jobs. The spam filter does spam and nothing else.

A chatbot feels like it can do anything, but it is still narrow. Its job is to carry on text in a useful way. It feels general because language covers everything we talk about.

**General AI**, or AGI, would think across any area the way a person can, without being trained for each job. Nobody has built it yet. It is a research aim, and a lot of the hype you hear comes from talking about today's chatbots as if they already were AGI.

## Common mistakes
<!-- bite: 15c5208f-9fe6-4da9-aa81-4f4511d60560 -->

1. **Using AI and ML as the same word.** All machine learning is AI, but not all AI is machine learning. The hand-written chess program is the proof.
2. **Hearing "AI" and assuming it learns.** The word tells you the job, not the method. Ask whether it is hand-written rules, machine learning or deep learning, because the three cost differently and fail differently.
3. **Taking "the AI understands" literally.** People say it all the time, and it's a handy shorthand. What really happens is that the machine gives answers that match a pattern well. That is not the same as understanding the way you do, so check its answers before you trust them.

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

   AI, but not machine learning. AI is about what the machine does, not how it does it. A hand-written rules system still counts as AI, but nothing was learned from data, so it isn't ML.

   </details>

3. <!-- q: mcq id="d2d03d96" -->
   Which kind of AI exists today, including LLMs?

   - [x] Narrow AI
   - [ ] General AI (AGI)

   <details><summary>Answer</summary>

   Narrow AI. Everything that exists today is built for one job or a small family of jobs. Chatbots feel general because language covers everything, but AGI is still a research aim.

   </details>

4. <!-- q: mcq id="5b0e7c21" -->
   A bank builds a fraud checker. It learns from 50,000 past card payments, each marked fraud or not fraud, using a decision tree. There is no neural network in it. Which boxes is it in?

   - [ ] AI only
   - [x] AI and machine learning, but not deep learning
   - [ ] AI, machine learning and deep learning
   - [ ] None of them

   <details><summary>Answer</summary>

   AI and machine learning. It learned its rules from marked examples, so it is ML, and all ML is AI. With no layered neural network inside, it isn't deep learning.

   </details>

5. <!-- q: open id="86536574" -->
   Someone says "let's use AI for this". Why is it worth asking whether they mean hand-written rules, machine learning or deep learning?

   <details><summary>Answer</summary>

   Because the three cost differently and fail differently. Hand-written rules are cheap and readable but easy to dodge and need constant updating. A small ML model learns patterns from examples, learns quickly and costs little. Deep learning is the expensive one, and it earns its cost on messy input like photos, sound and long text.

   </details>

## Before moving on
<!-- bite: 4be9165e-4505-4aca-b7ff-078ca6c8c858 -->

You now know that AI is a machine doing things intelligently, that machine learning is one way to get there by learning from examples, and that deep learning is one way of doing machine learning. What machine learning ends up with after learning is called a **model**. **Next:** [[machine-learning/01-foundations-of-ml/02-what-is-a-model|What Is a Model]] opens one up, so you can see the numbers inside it.

## Related
<!-- bite: 0b7335a4-e942-4f75-b338-6ce572cf4eb9 -->
- [[machine-learning/01-foundations-of-ml/02-what-is-a-model|what-is-a-model]]
- [[ai-engineering/02-how-llms-work/index|llms]]
- [[ai-engineering/03-the-model-landscape|other-model-types]]
- [[ai-engineering/01-the-ai-engineer-role|choosing-the-right-ai-tool]]
