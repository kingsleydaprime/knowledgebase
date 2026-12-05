---
id: 33e6ae76-785e-4eaf-bb21-0ef95d1ae756
---

# Models and Algorithms

Next to "model", another word you'll hear everywhere is "algorithm". But what is an algorithm, and how is it different from a model?

## Before you start
<!-- bite: 51195b9e-a9c1-4225-ae69-012bea001bf9 -->

You should have read [[machine-learning/01-foundations-of-ml/02-what-is-a-model|What Is a Model]], so you know a model is a rule with learned numbers, like Mama Put's $\text{plates} = 71 - 15 \times \text{rained}$.

After this lesson you will be able to:

1. Say what an algorithm is and what a model is, and how they're connected.
2. Run a learning algorithm by hand on six days and get its model.
3. Show that the same data gives different models with different algorithms.
4. Read a sentence like "we trained a decision tree" and say which word means which.

## What this lesson is about
<!-- bite: fd1f4da2-71be-4d4d-ab39-df59dad21a8a -->

In the last lesson we got a model, $71 - 15 \times \text{rained}$, but we skipped *how* we got it. Something worked out the 71 and the $-15$ from six days. That something is an **algorithm**.

Machine learning books and courses use "model" and "algorithm" all the time, and often for the same thing: "the KNN algorithm", "a KNN model". It can make you go like ehn? which one is it? This lesson separates them, using Mama Put's six days the whole way through.

## Think of it like this
<!-- bite: d7f6340f-c97a-449a-a8f7-0399b53984c0 -->

A recipe and a cake. The recipe is a list of steps: mix, pour, bake for 30 minutes. The cake is what you get at the end. Same recipe with different ingredients gives a different cake. Different recipes with the same ingredients give different cakes too.

In machine learning, the algorithm is the recipe, the data is the ingredients, and the model is the cake.

**Where the picture stops working.** You eat a cake once. A model is used again and again, every morning, to answer new questions. And for one algorithm we'll meet, the "cake" is just the ingredients kept in the cupboard: the model *is* the stored data.

## Terms used in this lesson
<!-- bite: 85b111b1-0b3d-4bbf-b6a2-7d36ab975a7b -->

1. **Algorithm**: This is a fixed list of steps that turns an input into an output. A recipe is one; so are the steps for long division.
2. **Learning algorithm**: This is also called a **training algorithm**. It is an algorithm whose input is examples and whose output is a model.
3. **Model**: This is the rule the learning algorithm produces. It holds the learned numbers and gives answers for new inputs.
4. **Model type**: This is also called a **model family**. It is the shape a model has before its numbers are filled in, such as "a straight-line rule" or "a tree of yes/no questions".
5. **Hyperparameter**: This is a setting you choose before training, which the algorithm doesn't learn. "Look at the 2 most similar days" is one: you picked 2.

## The algorithm that made 71 and −15
<!-- bite: 269b6e7b-0959-43d1-aa97-e98d43a47754 -->

Here are the steps that turned Mama Put's six days into her model. On the dry days she sold 70, 74, 72 and 68 plates; on the rainy days, 57 and 55.

1. Split the days into dry days and rainy days.
2. Average each group: dry is $(70 + 74 + 72 + 68) \div 4 = 71$, rainy is $(57 + 55) \div 2 = 56$.
3. The starting number is the dry average: **71**.
4. Rain's number is the rainy average minus the dry average: $56 - 71 = $ **$-15$**.

Those four steps are the **algorithm**. It's called **least squares**, because the line it finds makes the squared mistakes on the six days as small as they can be. (With more than one input it needs more maths, but the job is the same.) Its output, $71 - 15 \times \text{rained}$, is the **model**.

## Seeing the algorithm and the model
<!-- bite: dbcdac65-1872-4b1a-b4e0-64982c527cb7 -->

Here is where each one sits, from the six days to tomorrow's answer.

![The flow from data to answer: the six past days go into the learning algorithm, least squares, which runs once and outputs the model, plates = 71 minus 15 times rained. Tomorrow's input, rained = 1, goes into the model, which answers 56 plates. The algorithm is not used again until the model is retrained.](../images/ml-algorithm-to-model.svg)

Notice that once the model exists, the algorithm steps aside. Every morning Mama Put uses the model. The algorithm only runs again when she wants new numbers, say after a few more months of sales.

## Same days, three algorithms
<!-- bite: 24ec63b9-49e7-468f-afc8-74f4483cb1fc -->

But is least squares the only recipe? No. Go back to the cake: same ingredients, different recipe, different cake. So let's feed the same six days to two other algorithms and see what each one makes.

1. **"Take the average of every day."** The algorithm is one step: $(70 + 74 + 57 + 72 + 55 + 68) \div 6 = 396 \div 6 = 66$. The model it makes is "always say 66". It ignores rain completely.
2. **Least squares**, as above. The model is $71 - 15 \times \text{rained}$.
3. **"Keep every day; to answer, find the 2 most similar days and average them."** This is called **K-nearest neighbours** (KNN), with $K = 2$. Training does almost nothing: it just stores the six days. For a rainy day, the 2 most similar days are the two rainy ones, so it answers $(57 + 55) \div 2 = 56$.

## Seeing three models from one set of days
<!-- bite: 8d50aa8a-9593-442c-881d-d972eec873c3 -->

Here are the three side by side, each answering for a rainy day.

![The same six days go into three learning algorithms. Taking the average makes the model always say 66, which predicts 66 plates for a rainy day. Least squares makes the model plates = 71 minus 15 times rained, which predicts 56. K-nearest neighbours with K = 2 makes a model that is just the six stored days, and averages the two most similar, predicting 56.](../images/ml-three-algorithms.svg)

Same ingredients, three cakes. And the third one is the case the everyday picture warned about: KNN's model isn't a few numbers at all. It's the stored days themselves, plus the choice $K = 2$. That's why KNN is called a **lazy learner**: it puts off the work until you ask a question. You'll meet it properly in [[machine-learning/06-classical-ml/02-k-nearest-neighbours-1|K-Nearest Neighbours 1]].

## Why one name means both
<!-- bite: cc058ce9-baf9-457a-b750-5d91d9ef1092 -->

So if the algorithm and the model are different things, why do people say "the KNN algorithm" one minute and "a KNN model" the next? Because in machine learning, **each model type comes with its own learning algorithm**, and the pair share one name. "Linear regression" names the straight-line model *and*, loosely, the way it's fitted. "Decision tree" names the tree *and* the method that grows it.

## The names side by side
<!-- bite: aca1244e-a1fe-44fa-ad4e-0b56a30b7142 -->

Here are the ones you've met so far, side by side:

| Name you'll hear | The algorithm: how it learns | The model: what it learns |
|---|---|---|
| Linear regression | least squares, or gradient descent | a starting number, and one number per input |
| Decision tree | pick the best yes/no question, split the days, repeat | a tree of yes/no questions with an answer at each end |
| K-nearest neighbours | store the examples | the stored examples, plus $K$ |
| Neural network | gradient descent | many layers of numbers |

**Gradient descent** is a recipe you'll meet properly later. In plain words: guess the numbers, see how wrong the answers are, nudge the numbers a little to be less wrong, and repeat. Look at the first and last rows: it shows up in both. One learning algorithm can train many model types. That's the other reason the two words don't line up one-to-one.

## How to tell which one is meant
<!-- bite: f6c3bee5-e946-4503-9c96-3d98ccaa5a67 -->

So when you read "algorithm" or "model" in a book, how do you know which one is really meant? Ask what the sentence is talking about:

1. **About the learning:** the steps, how long training takes, how many rounds, how it handles big data. That's the **algorithm**. "The tree algorithm picks the question with the highest information gain."
2. **About the thing that answers:** its numbers, its predictions, its accuracy on new days, saving it to a file, putting it in an app. That's the **model**. "The model predicts 56 plates." "We saved the model and served it."

## The same split in code
<!-- bite: a3dc2ee8-65a8-498f-89d2-9d2317b959fa -->

You'll see the same split in code. In [[machine-learning/01-foundations-of-ml/10-scikit-learn-1/index|scikit-learn 1]], `LinearRegression()` makes an empty model of the straight-line type, `.fit(X, y)` runs the learning algorithm on your data, and afterwards the object *is* the trained model, holding 71 and $-15$. When you save it to a file, you save the model, not the algorithm.

There's one more word you'll hear thrown around: **hyperparameter**. But what is that? Look at KNN's $K = 2$. Nobody learned that 2. You chose it before training. Mama Put's 71 and $-15$ were **learned**: they're parameters. KNN's $K = 2$ was **chosen**: it's a hyperparameter. The algorithm finds the parameters; you set the hyperparameters, and later lessons show how to choose them well.

A one-sentence version for an exam: a learning algorithm is the procedure that takes training data and produces a model; the model is the resulting function, with its learned parameters, that makes predictions on new data.

## Common mistakes
<!-- bite: 6c739359-a479-4352-aa2e-6d2e9a3db720 -->

1. **"I'll pick the best algorithm" when you mean the best model.** You compare models (on held-back days), then name the algorithm that made the winner.
2. **Thinking the algorithm runs every time you predict.** Training runs once; predicting uses the finished model. (KNN is the exception that does its real work at prediction time, which is why it's slow to answer on big data.)
3. **Calling $K$ a parameter.** It's a hyperparameter: nothing learns it, you set it.

## Check your understanding
<!-- bite: 268f3c70-1aea-447b-b0d1-345ca6fc1395 -->

Try each one before you open the answer.

1. <!-- q: mcq id="fd2006d3" -->
   A spam filter is built by running a method over 10,000 labelled emails. The result is saved to a file and used by the email app. What is in the file?

   - [ ] The learning algorithm
   - [x] The model
   - [ ] The 10,000 emails
   - [ ] The hyperparameters only

   <details><summary>Answer</summary>

   The model: the learned rule (its parameters) that the app uses to label new emails. The algorithm was used to make it and isn't needed to use it.

   </details>

2. <!-- q: exact id="9d70fd83" answer="45" accept="45 sticks" -->
   A suya seller sold 40, 50, 42 and 48 sticks on four days. The learning algorithm is "take the average of every day". What does the model it makes predict for tomorrow?

   <details><summary>Answer</summary>

   $(40 + 50 + 42 + 48) \div 4 = 180 \div 4 = 45$ sticks, every day, whatever the weather.

   </details>

3. <!-- q: gap id="1ecf04e2" answers="algorithm;model" -->
   Least squares is a learning ___. The rule it outputs, $\text{plates} = 71 - 15 \times \text{rained}$, is the ___.

   <details><summary>Answer</summary>

   Algorithm, then model. The algorithm is the steps; the model is what they produce.

   </details>

4. <!-- q: mcq id="8107f490" -->
   A shop uses K-nearest neighbours with $K = 5$ to predict how many loaves of bread it will sell. It has stored 300 past days. Which of these is a hyperparameter?

   - [x] $K = 5$
   - [ ] The 300 stored days
   - [ ] The predicted number of loaves for tomorrow
   - [ ] The number of loaves sold on one of the stored days

   <details><summary>Answer</summary>

   $K = 5$. You chose it before training; nothing learned it. The stored days are what the model holds, the prediction is its output, and one day's sales is just part of the data.

   </details>

5. <!-- q: mcq id="dac5a026" -->
   "Training took 3 hours because the algorithm made 200 passes over the data." Which word is this sentence mostly about?

   - [x] The algorithm
   - [ ] The model

   <details><summary>Answer</summary>

   The algorithm: it's about how learning happened (time, passes over the data). A sentence about predictions, accuracy or saving would be about the model.

   </details>

6. <!-- q: open id="6ea7362e" -->
   People say both "the decision tree algorithm" and "a decision tree model". Explain why both are correct, and what each one refers to.

   <details><summary>Answer</summary>

   Each model type comes with its own learning algorithm, and the pair share a name. "The decision tree algorithm" is the method that grows the tree: choose the best yes/no question, split the examples, repeat. "A decision tree model" is the finished tree of questions with an answer at each end, which is used to predict.

   </details>

## Before moving on
<!-- bite: 10327b7f-0662-4d4f-9700-95e88a5b83b1 -->

You can now pull the two words apart: the algorithm is the method that learns, the model is the rule it leaves behind. The three algorithms here all had one thing in common: every day came with its answer (how many plates were sold). Not every algorithm gets answers. Some get only the days and must find patterns alone, and some learn from rewards instead. Those are the **types of learning**, starting with [[machine-learning/01-foundations-of-ml/04-types-of-learning-1|Types of Learning 1]].

**Recap:** a learning algorithm takes examples and produces a model; the model holds the learned parameters and answers new inputs. The same data gives different models with different algorithms. One name often covers a model type and its algorithm, and one algorithm (gradient descent) can train many model types. Parameters are learned; hyperparameters are chosen.

## Related
<!-- bite: 144f4a5c-6fdf-420f-8895-6184ae367bde -->

- [[machine-learning/06-classical-ml/index|Classical ML]]: each classic model type with its learning algorithm, one at a time.
- [[machine-learning/07-linear-algebra-calculus-and-optimisation/03-optimization|Optimisation]]: gradient descent, the algorithm that trains most big models.

## About this lesson
<!-- bite: 6a6acee3-25ab-4555-88aa-72811576bbdb -->

**Level:** Beginner. Lesson 3 of section 01. **Covers:** algorithms and learning algorithms, models and model types, least squares worked by hand, three algorithms on the same data, why one name covers both, how to tell which is meant, parameters versus hyperparameters. Written 2026-11-29 because the subject used both words without ever separating them. **Checked:** the six-day numbers (71, $-15$, 66 and the KNN answer 56) and the suya average (45) are asserted by `scripts/diagrams/ml_foundations.py`.
