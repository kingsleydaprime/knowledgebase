---
id: f46eb353-9800-4c4b-9e31-6b3968a7e38b
---

# What Is a Model

At the end of the last lesson we said that what machine learning ends up with is called a model. But what is a model?

## Before you start
<!-- bite: 0c18e2b1-e0dc-484e-829f-61a2b8c28c59 -->

You should have read [[machine-learning/01-foundations-of-ml/01-what-is-ai|What Is AI, Actually]], so you know machine learning means learning from examples. No maths or code is needed yet.

After this lesson you will be able to:

1. Say what a model is in one sentence, and point at its numbers.
2. Use a small model by hand to make a prediction.
3. Tell training (making the model) from inference (using it).
4. Explain why a model is judged on examples it has never seen.

## What a model is
<!-- bite: 8d3b43ff-1741-41fb-9b5d-b2bffceb2d89 -->

Every morning Mama Put has to decide how many plates of jollof to cook. Over the years she has learned something like "on a normal day I sell about 71 plates, and rain takes about 15 off". She never wrote that down as a rule. She learned it from watching many days go by.

That sentence in her head is a model. It takes something she knows (did it rain?) and gives an answer (how many plates). And the numbers in it, 71 and 15, weren't given to her by anyone. They came from experience.

A machine learning model is the same thing, made by a computer: **a rule that turns an input into an answer, whose numbers were learned from examples.** This lesson takes it apart one piece at a time: the numbers, how they're learned, how the rule is used, and how we know it's any good.

## Think of it like this
<!-- bite: d039f20a-9315-4349-b94e-cd3d5f48c5c5 -->

You want to guess how long your walk to school takes. You time it for a week: about 20 minutes, and 5 more when it rains. Now you have a rule: "20 minutes, plus 5 if it rains." Tomorrow it's raining, so you leave 25 minutes early. You didn't time tomorrow's walk. You used your rule.

The week of timing is the learning. The rule is the model. Leaving 25 minutes early is using it.

**Where the picture stops working.** You can explain your rule, and you'd notice if a new road opened. A computer's model can have millions of numbers that nobody can read one by one, and it won't notice the world has changed unless someone trains it again.

## Terms used in this lesson
<!-- bite: 013cd8e0-7a76-4d81-af8e-2074586a423d -->

1. **Model**: This is a rule that turns an input into an answer. Its numbers were learned from examples.
2. **Parameter**: This is also called a **weight**. It is one of the numbers inside a model that was learned, like 71 or $-15$ in Mama Put's rule.
3. **Training**: This is the step where the model's numbers are learned from examples. It is also called **fitting**.
4. **Inference**: This is using a trained model to answer for a new input. The numbers don't change while you do it. It is also called **predicting**.
5. **Generalisation**: This is a model giving good answers for inputs it has never seen. It's the whole point of training.
6. **Overfitting**: This is a model that learned its training examples too well, quirks and all, so it does badly on new ones.

## The numbers are the model
<!-- bite: 29289151-d544-4cc0-b1e8-194cb9d67435 -->

Here are six days from Mama Put's notebook. On the four dry days she sold 70, 74, 72 and 68 plates. On the two rainy days she sold 57 and 55.

The rule we learn from them is:

$$\text{plates} = 71 - 15 \times \text{rained}$$

where $\text{rained}$ is 1 on a rainy day and 0 on a dry day. The 71 is the average dry day: $(70 + 74 + 72 + 68) \div 4 = 71$. The average rainy day is $(57 + 55) \div 2 = 56$, which is 15 fewer, so rain's number is $-15$.

![Six days plotted: four dry days at 70, 74, 72 and 68 plates, two rainy days at 57 and 55. An orange line passes through 71 at dry (the average dry day) and 56 at rained (the average rainy day). The slope is labelled minus 15: rain takes 15 plates off.](../images/ml-rain-fit.svg)

## Where the model's knowledge lives
<!-- bite: 593b3b8b-70f5-4a1f-8d60-339291de3562 -->

Look at what those two numbers, 71 and $-15$, are doing. They are the model's **parameters**. Everything the model knows about Mama Put's sales is in them. Throw away the six days, keep the two numbers, and you can still predict.

A big model is the same idea with far more numbers. A model with "7 billion parameters" has 7 billion of these, and no single one means much by itself. The knowledge is spread across all of them together.

## Using the model
<!-- bite: 3139a4ea-0f5f-4ba8-ad6e-21e416ec91f0 -->

Tomorrow the forecast says rain. Put $\text{rained} = 1$ into the rule:

$$71 - 15 \times 1 = 56 \text{ plates}$$

![The model as a box: the input rained = 1 goes in, the rule plates = 71 minus 15 times rained, holding the learned numbers 71 and minus 15, works on it, and the answer 56 plates comes out.](../images/ml-model-box.svg)

Look at what happened. Nothing was learned. The numbers stayed 71 and $-15$. We only used them. Before reading on: what does the model say for a dry day? (71, because $-15 \times 0$ is 0.)

## Training and inference are two different jobs
<!-- bite: 5c821790-a19b-485b-91d1-ab13df58e2cb -->

Two words you'll hear all the time with models are **training** and **inference**. But what are they? They are the two lives of a model, and they're very different.

1. **Training** is where the numbers come from. The computer looks at many examples with their answers, and adjusts the numbers until the rule's answers match the examples as closely as it can. It can be slow and expensive: seconds for Mama Put's six days, weeks of many computers for a chatbot. It happens once, or now and then when the model is updated.
2. **Inference** is using the finished rule on a new input. It's quick, and the numbers don't move.

## Seeing the two jobs
<!-- bite: b9d335d0-9471-4aa8-a19d-5d16eda99694 -->

Here are the two jobs side by side, with Mama Put's numbers.

![Two phases. Training, done once: the six past days with their plates go in, the numbers are learned, and the model ends up holding 71 and minus 15. Inference, every morning: tomorrow's input, rained = 1, goes into the same model and the answer 56 plates comes out, with no numbers changed.](../images/ml-train-vs-infer.svg)

When you chat with a chatbot, that's inference. It isn't learning from your message as you type. (Some companies keep conversations to help train a *future* version, but that's a separate training run, later.)

## The shape of the rule
<!-- bite: 04b9c3c6-dc26-4fa1-a59b-31ab015e6f88 -->

Mama Put's rule has one shape: a starting number, plus a number times each input. That's called a **linear** rule, because on a chart it's a straight line.

Other models have other shapes. A **decision tree** is a set of yes/no questions: "Did it rain? Is it a weekend?", with an answer at the end of each path. And remember the **neural network** from the last lesson? That's a shape too: layers stacked one on another, each multiplying and adding, then bending the result a little.

The shape is chosen before training. Training only fills in the numbers. So a model has two parts, its shape and its numbers. Mama Put's shape has two numbers. A neural network can have billions. So are more numbers better?

## More numbers isn't always better
<!-- bite: 0f009e20-8b25-4b4c-a7d7-90be7dc0ebf5 -->

Not always. More numbers let a model catch more complicated patterns, but they come with a price. A model with more numbers:

1. **Needs more examples.** Six days can set two numbers well. They can't set a hundred.
2. **Costs more** to train and to use.
3. **Can memorise instead of learn.** With enough numbers, a model can store every training day's quirks, like "the 3rd of March sold 74 because of a wedding", instead of the real pattern.

That third one is called **overfitting**, and it leads straight to the most important idea in this lesson.

## Generalisation, the real goal
<!-- bite: 658c3463-d851-4471-86bf-ff9d9f337092 -->

Getting the six days right is easy. A model that just memorised them would be perfect on them. But Mama Put doesn't need to know about last Tuesday. She needs tomorrow.

So the job of a model is to give good answers for days it **has never seen**. That's called **generalisation**. And it means we can't judge a model on the days it learned from. We hold some days back, never show them during training, and test the model on those. A score measured on held-back days is honest; a score on the training days is not.

You'll do exactly this in [[machine-learning/01-foundations-of-ml/11-scikit-learn-2/index|scikit-learn 2]], keeping 2025 back and testing a model trained on 2024.

A one-sentence version for an exam: a model is a function whose parameters were learned from training data, used at inference time to predict outputs for new inputs, and judged by how well it generalises to data it was not trained on.

## Common mistakes
<!-- bite: 393bd10b-cf38-4347-b3fc-e1a4ed668ab8 -->

1. **"The model learned X" doesn't mean it holds a rule you can read.** Mama Put's two numbers are readable. A model with millions of numbers only gives answers that match X; there's often no single place inside it where X lives.
2. **Perfect on training data is a warning, not a win.** It's the sign of overfitting.
3. **Mixing up training and using.** "Running the model" is inference. It doesn't make the model learn anything new.

## Check your understanding
<!-- bite: 2ccb2a32-fdeb-4aae-b114-b4c2f78f50fa -->

Try each one before you open the answer.

1. <!-- q: mcq id="54419df8" -->
   What is a machine learning model?

   - [ ] A set of if/else rules typed in by a programmer
   - [x] A rule that turns inputs into answers, whose numbers were learned from examples
   - [ ] A database holding all the training examples
   - [ ] A program that searches the internet for answers

   <details><summary>Answer</summary>

   A rule whose numbers (parameters) were learned from examples. A hand-typed rule isn't learned, and a model doesn't need to keep its examples once its numbers are set.

   </details>

2. <!-- q: exact id="9c64117b" answer="80" accept="80 plates" -->
   A suya seller's model is $\text{sticks} = 60 + 20 \times \text{weekend}$, where weekend is 1 on Saturday and Sunday and 0 otherwise. How many sticks does it predict for a Saturday?

   <details><summary>Answer</summary>

   $60 + 20 \times 1 = 80$ sticks.

   </details>

3. <!-- q: mcq id="b66c3912" -->
   You ask a chatbot a question and it answers. Which phase is that?

   - [ ] Training
   - [x] Inference

   <details><summary>Answer</summary>

   Inference: the trained model is used on a new input, and its numbers don't change. Training happened before you ever typed.

   </details>

4. <!-- q: gap id="9a42c298" answers="overfitting|overfit" -->
   A model scores perfectly on the days it trained on but badly on new days, because it memorised their quirks instead of the pattern. This is called ___.

   <details><summary>Answer</summary>

   Overfitting. It isn't a sign of a smart model; it's the opposite.

   </details>

5. <!-- q: mcq id="e67353c2" -->
   Which of these are real costs of a model with many more parameters? Choose all that apply.

   - [x] It needs more examples to set its numbers well
   - [x] It costs more to train and to use
   - [x] It's more likely to overfit
   - [ ] It can no longer make predictions

   <details><summary>Answer</summary>

   The first three. A big model can still predict; it just costs more and needs more data to learn well.

   </details>

6. <!-- q: open id="d01d23ed" -->
   What is generalisation, and why should a model be tested on examples held back from training?

   <details><summary>Answer</summary>

   Generalisation is giving good answers for inputs the model has never seen, which is the point of training. A model can get its training examples right just by memorising them, so a score on those says little. Examples held back from training show how it will do on tomorrow.

   </details>

## Before moving on
<!-- bite: 9ee17b17-8d2b-4bc0-90f4-4650abdf3004 -->

You can now say what a model is (a rule with learned numbers), use one by hand, and tell training from inference. But we skipped a question: *how* did the computer get from six days to 71 and $-15$? Something has to do the learning, and that something is called an **algorithm**. People mix the two words up all the time. [[machine-learning/01-foundations-of-ml/03-models-and-algorithms|Models and Algorithms]] pulls them apart.

**Recap:** a model is a rule with parameters learned from examples. Training sets the parameters; inference uses them on new inputs without changing them. A model is judged by how well it generalises to examples it never trained on, and too many parameters for the data leads to overfitting.

## Related
<!-- bite: d3fd6674-fe3b-4bd4-b382-eaa90b3ff12f -->

- [[machine-learning/07-linear-algebra-calculus-and-optimisation/03-optimization|Optimisation]]: how training adjusts the numbers, step by step, in bigger models.
- [[ai-engineering/02-how-llms-work/index|How LLMs Work]]: a model with billions of parameters, and the same training/inference split.

## About this lesson
<!-- bite: 25bba137-f401-4798-9057-340641ac8822 -->

**Level:** Beginner. Lesson 2 of section 01. **Covers:** what a model is, parameters, using a model by hand, training versus inference, the shape of a model, why more parameters isn't always better, generalisation and overfitting. Rewritten on 2026-11-29 to the course standard and moved from section 00 to the start of section 01, so it comes before the first model you train. **Checked:** the six-day numbers (71, $-15$, 56) are asserted by `scripts/diagrams/ml_foundations.py`, the same example [[machine-learning/01-foundations-of-ml/10-scikit-learn-1/index|scikit-learn 1]] works through with code.
