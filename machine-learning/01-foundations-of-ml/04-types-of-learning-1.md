---
id: 1a40de71-3a12-44be-9dad-207800bb85c9
---

# Types of Learning 1: What ML Is, and Supervised Learning

Machine learning comes in types: supervised, unsupervised and more. But what are they, and how do you tell them apart?

## Before you start
<!-- bite: 7051d644-480e-4c52-afab-bee332513b6a -->

You should have read [[machine-learning/01-foundations-of-ml/03-models-and-algorithms|Models and Algorithms]], so you know a learning algorithm takes examples and produces a model. If you can read a table of rows and columns, you are ready.

After this lesson you will be able to:

- say what machine learning is in one sentence, and name its types;
- tell a classification problem from a regression problem by looking at the output;
- point at the samples, the features and the label in any dataset.

## What machine learning is
<!-- bite: 48abf378-a45e-48a1-ae1f-ad8afed4adc5 -->

You already know machine learning means learning from examples. My class notes put it like this.

Machine learning is about extracting knowledge from data. It is also known as predictive analytics or statistical learning. ML teaches systems to think and understand like humans by learning from the data.

### Types of Machine Learning

1. Supervised
2. Unsupervised
3. Reinforcement

My class notes stop at these three. You'll also hear of **semi-supervised** and **self-supervised** learning (it's how chatbots are trained), so this subject teaches all five: supervised here, the rest in the next three lessons.

## Think of it like this
<!-- bite: 4b4e4219-94d6-43ce-85b3-626bd2f9bd66 -->

Think of three ways a child learns.

1. You point at animals: "that's a dog", "that's a cat", until the child names a new one alone. Every example came with its answer.
2. You pour toys on the floor and say nothing. The child sorts them into piles anyway. Nobody gave any answers.
3. The child learns to ride a bicycle. Nobody explains balance. They fall, try again, and the falls teach them.

![Three panels. Supervised: animal cards each tagged dog or cat, then a new animal the child names "cat!" alone; every example has its answer. Unsupervised: circles and squares poured out mixed, then sorted into a pile of circles and a pile of squares that nobody named; no answers, find the groups. Reinforcement: a bicycle, then wobble, fall (ouch), try again, ride; the falls are the teacher, only a result after each try. Caption: same child, what changes is what comes with each example.](../images/ml-child-learns.svg)

Those are the three types in my notes: **supervised**, **unsupervised** and **reinforcement**.

## Where the picture stops working
<!-- bite: 964e661b-3fef-484a-9b4a-22808651d221 -->

A child understands what a cat *is*. A model doesn't. It only finds patterns in numbers, so if every cat photo you showed it was taken indoors, it may decide "indoors = cat". And the toy-sorting child knows what the toys are; a model sorting data may group things by something you never meant, like colour.

## How you tell the types apart
<!-- bite: 5a537f6f-e082-436e-a30b-3a5c1ac073c3 -->

Each type of learning is named after **what the data comes with**. Ask that one question about any problem and you'll know its type.

![A chart that starts from the question "What does your data come with?" and branches five ways: every example has its answer leads to supervised, no answers at all leads to unsupervised, a few answers and many without leads to semi-supervised, the answer is inside the data leads to self-supervised, and only a score after each try leads to reinforcement.](../images/ml-four-types.svg)

Keep this picture in mind. Each of the next lessons takes one branch of it.

## The example we'll carry through: Mama Put
<!-- bite: 68b72154-c842-4733-b3d2-e2eb27109d5d -->

You've met **Mama Put** in the last two lessons. Here is her whole story, because she stays with us all through this subject. She sells jollof rice by the roadside. Every morning she has to decide how many plates to cook. Cook too few and customers go home hungry (money lost). Cook too many and food is wasted (money lost again).

She has a notebook where she writes down every day: the date, whether it rained, whether it was the end of the month (when people have just been paid), and how many plates she sold. That notebook is her **data**. By the end of this subject you'll have built her a model that reads tomorrow's details and says "cook about 56 plates", and put it online so her ordering app can ask it every morning.

Okay!!! Let's see what kind of learning that is.

## Supervised Learning
<!-- bite: 8cf34540-5ac1-4166-8ceb-e37c9d91ce41 -->

Supervised learning is ML that learns from input/output pairs. This is used to predict a certain outcome from a given input. It trains a model on labeled data to predict and classify new, unseen data.

Supervised learning is used whenever we want to predict a certain outcome from a given input. The machine learns from these input/output pairs, which comprise our training set. Our goal is to make accurate predictions for new, never-before-seen data.

> **NB:** The user provides the algorithm with pairs of inputs and desired outputs and the algorithm finds a way to produce the desired output given the input.

## Seeing supervised learning on Mama Put's notebook
<!-- bite: 699385c5-c4d0-4bb8-b2fc-b04b259c1d04 -->

Mama Put's notebook is exactly "input/output pairs". For each past day, the **input** is what she knew in the morning (the day, the rain), and the **output** is what she sold. The output is also called the **label**: it is the answer written next to each example.

![Supervised learning: three past days, each with its inputs (Saturday rain, Monday dry, Friday dry) and its answer (57, 70 and 74 plates), go into training, which makes a model; the model then takes a new day, Sunday with rain, and predicts 56 plates.](../images/ml-supervised-flow.svg)

Look at the two halves of the picture. On the left, the past: inputs **and** answers. On the right, the future: inputs only, and the model fills in the answer. That's why it's called *supervised*: during training the answers are there, like a teacher marking every exercise.

## Supervised learning examples: spam and zip codes
<!-- bite: 8a519944-4222-44e5-92b1-ce12ccc73515 -->

Each example below names the input, the output, and the data the machine learns from.

**1. Identifying spams in emails**

- **Inputs:** large number of email content/features
- **Output:** Whether any emails are spam
- **Goal:** When given a new email, the algorithm will then produce a prediction as to whether the new email is spam.

**2. Identifying the zip code from handwritten digits on an envelope**

- **Inputs:** scan of the handwriting
- **Outputs:** The actual digits in the zip code
- **Data set:** Collection of many envelopes

## Supervised learning examples: tumours and fraud
<!-- bite: e6600306-6028-49fd-8327-8ed1eb2fa4f5 -->

Two more, in the same shape: input, output, dataset.

**3. Determining whether a tumor is benign based on a medical image**

- **Input:** the image
- **Output:** The tumor is benign
- **Dataset:** Database of medical images

**4. Detecting fraudulent activity in credit card transactions**

- **Inputs:** Credit card transaction
- **Output:** Fraudulent or not
- **Dataset:** Storing all transactions

Notice what all four share: somebody, at some point, wrote down the right answer for many past examples. A person marked emails as spam. A doctor confirmed which tumours were benign. That labelling work is the price of supervised learning, and it's the reason the other types exist.

## How supervised learning works
<!-- bite: 0b89bb84-a81a-4b63-b2bb-b8dbbbdd33f2 -->

So how do you actually do supervised learning, from a notebook to a model you can trust? These are the steps from my notes, in order.

1. Collect a dataset
2. Split the dataset
3. Train the data
4. Build the model
5. Test set
6. Evaluate

## The six steps on Mama Put's data
<!-- bite: 8047bd82-510b-4da9-bc30-81631f5e2fa2 -->

Here's what each step means for Mama Put, so the list isn't just words.

1. **Collect a dataset.** Copy two years of her notebook into a table: one row per day.
2. **Split the dataset.** Put the last few months aside and don't show them to the model. They are the exam.
3. **Train the data.** Give the model the rest (inputs and answers) so it can look for the pattern, such as "rain means fewer plates".
4. **Build the model.** The pattern it found is the model, for example "start from 71 plates, take off 15 if it rains".
5. **Test set.** Now give it the hidden months' inputs only, and let it predict each day's plates.
6. **Evaluate.** Compare its predictions with what she really sold. "Off by 6 plates on an average day" is a score she can understand.

Why hide part of the data? Because a model that has seen the answers can just remember them. The exam must be on days it has never seen, exactly like the real future. Section 03 does this split properly.

## Types of supervised learning
<!-- bite: a8c0b5d2-91af-4596-a575-1989e84d788e -->

Look back at the examples. Spam gets a yes-or-no answer. Mama Put's gets a number of plates. That difference in the answer splits supervised learning in two.

There are two major types of supervised machine learning which are:

1. Classification
2. Regression

The difference is the output: a class label for classification, a number for regression. The next two bites take each one.

## Classification
<!-- bite: 3245de0e-e4a1-4520-ac95-665b367b4d03 -->

*The output is a categorical value, e.g. spam vs not spam.*

The goal is to predict a class label, which is a choice from a predefined list of possibilities.

Classification is sometimes separated into:

- **Binary classification:** the special case of distinguishing between exactly two classes. Example is classifying emails either as spam or not spam or trying to answer a yes or no answer.
- **Multiclass classification:** the classification between more than 2 classes. Example is the iris dataset.

For Mama Put, "Will I sell out today: yes or no?" is binary classification. "Which dish will sell best today: jollof, ofada or fried rice?" is multiclass.

## Regression
<!-- bite: c2743efe-6719-45ea-bba1-217afd756357 -->

*The output is a continuous variable, e.g. predicting stock prices.*

The goal is to predict a continuous number or a floating-point number in programming terms (or real number in mathematical terms).

"How many plates will I sell tomorrow?" is regression: the answer is a number, and 56 or 57 or 56.4 are all possible answers.

## Seeing classification against regression
<!-- bite: 01f60b9a-4980-4313-b052-67e46d1d8aaf -->

The quick test: **can the answer be any number on a scale, or must it be one of a few boxes?**

![On the left, classification: two boxes, spam and not spam, and the answer is one box (spam is highlighted). On the right, regression: a number line from 0 to 120 with the answer, 56.4 plates, marked on it.](../images/ml-class-vs-reg.svg)

Careful with numbers that are really boxes. A zip code is made of digits, but 23401 isn't "a bit more" than 23400; they are two different places. So reading a zip code is classification, even though the answer is written in numbers.

## Samples and Features
<!-- bite: e6f1a3f7-7b4e-4ef9-a116-a6fc270ad6b4 -->

We keep saying "a day in the notebook" and "what she knew in the morning". ML has its own words for these. Every dataset in ML, supervised or unsupervised, is made of these two things, so we need these words before we go further.

1. **Sample** (data point): Each entity or row.
2. **Features**: Columns, the properties that describe these entities.

In supervised learning, one more column is special:

3. **Label**: This is also known as the **target**. It is the column we want the model to predict, the answer written next to each sample.

## Seeing samples, features and the label
<!-- bite: 13945d51-2381-4382-96c0-94d5bf00901a -->

Here are the first three days of Mama Put's data as a table.

![A table with columns date, weekday, rained, payday_week and plates_sold, and three rows: 2024-01-01 Monday 0 0 61, 2024-01-02 Tuesday 0 0 51, and 2024-01-03 Wednesday 0 0 63. The middle row is marked as one sample, the weekday, rained and payday_week columns are marked as the features, and plates_sold is marked as the label.](../images/ml-samples-features.svg)

Each **row** is one day: one sample. The **weekday, rained and payday_week** columns describe the day: they are the features. **plates_sold** is the label. Notice that "rained" is written as 0 or 1 (0 means no, 1 means yes): models only understand numbers, so yes/no becomes 1/0.

The date is just there so we know which day is which. We don't feed it to the model as it is.

## How Machine Learning Works
<!-- bite: 2851566a-84aa-47da-b05e-d5c974753131 -->

Now that we know the types of ML and what a dataset is made of, here are the steps of a typical ML project.

1. Problem statement
2. Data collection
3. Data cleaning
4. Feature engineering
5. Explorative Data Analysis
6. Data Modeling
7. Model evaluation
8. Optimization and Deployment

## The steps on the Mama Put project
<!-- bite: 8db1fd1a-f4ce-48b2-84e5-c68a97ebe369 -->

This list is the map of this whole subject. For Mama Put: the **problem statement** is "how many plates to cook tomorrow". **Data collection** is her notebook. **Cleaning** fixes days she forgot to write down. **Feature engineering** turns the date into "is it the weekend?". **Exploratory data analysis** means drawing charts to see what's going on. **Modeling** and **evaluation** are training and testing. **Deployment** is putting the model online so her app can use it. Each one is a section later in the subject.

## Check your understanding
<!-- bite: 21235145-d5f9-4c98-b8fa-7a0c2a4bffbe -->

Try each one before you open the answer.

1. <!-- q: mcq id="4f22f857" -->
   A bank wants to predict tomorrow's exchange rate from today's data. Which type of supervised learning is that?

   - [ ] Classification
   - [x] Regression

   <details><summary>Answer</summary>

   Regression. The output is a continuous number (a floating-point number), not a choice from a list of classes.

   </details>

2. <!-- q: gap id="f272b40b" answers="binary;multiclass|multi-class" -->
   Fill in the gaps. Sorting emails into spam or not spam picks between exactly two classes, so it is ___ classification. Sorting iris flowers into three species is ___ classification.

   <details><summary>Answer</summary>

   Binary, then multiclass. Binary classification is the special case of distinguishing between exactly two classes. Multiclass classification is between more than two classes, like the iris dataset.

   </details>

3. <!-- q: exact id="9ada9ff0" answer="50" accept="fifty" -->
   A table holds 50 students, and for each one it has Age, Study Hours and GPA. How many samples does the dataset have?

   <details><summary>Answer</summary>

   50. Each student is one row, and each row is a sample. Age, Study Hours and GPA are the 3 features (the columns).

   </details>

4. <!-- q: mcq id="54425739" -->
   Which of these are supervised learning? Choose all that apply.

   - [x] Detecting fraud in credit card transactions, from past transactions marked fraud or not
   - [ ] Finding the topics in a set of blog posts
   - [x] Reading the zip code from a scan of handwritten digits
   - [ ] An agent learning to play a game from a reward score

   <details><summary>Answer</summary>

   Fraud and zip codes. Both learn from input/output pairs: we have the answers for past examples. Finding topics has no outputs, so it is unsupervised. Learning from a reward is reinforcement learning.

   </details>

5. <!-- q: mcq id="279844f1" -->
   A suya seller keeps this table and wants to predict the last column for tomorrow. What is the label?

   | day | rained | football match on | sticks sold |
   |---|---|---|---|
   | Fri | 0 | 1 | 140 |
   | Sat | 1 | 0 | 65 |

   - [ ] day
   - [ ] rained
   - [ ] football match on
   - [x] sticks sold

   <details><summary>Answer</summary>

   Sticks sold. The label is the answer the model learns to predict. Rained and football match on are the features, and each row (day) is a sample.

   </details>

6. <!-- q: mcq id="3f722132" -->
   A fruit seller wants a model that reads a mango's weight, length and colour (all numbers) and says which of four kinds it is: Ogbomoso, Julie, Peter or Sheri. Which kind of problem is it?

   - [ ] Regression, because the measurements are numbers
   - [ ] Binary classification
   - [x] Multiclass classification

   <details><summary>Answer</summary>

   Multiclass classification. The inputs are numbers, but the answer is one of four fixed boxes. The type is decided by the output, not the input.

   </details>

## Before moving on
<!-- bite: c64df41e-252f-4bc0-9d41-6cbf13fbe185 -->

Machine learning extracts knowledge from data. You tell the types apart by what the data comes with. Supervised learning learns from input/output pairs and is either classification (a class label) or regression (a number). Every dataset is samples (rows) and features (columns), and in supervised learning one column is the label.

**Next:** [[machine-learning/01-foundations-of-ml/05-types-of-learning-2|Types of Learning 2: Unsupervised Learning]]. Supervised learning needs someone to write the answers down. What if nobody did? That's where unsupervised learning comes in.

## Related
<!-- bite: 4064b29b-b67b-468f-8fc7-a8a24836cc0f -->

- [[machine-learning/06-classical-ml/02-k-nearest-neighbours-1|K-Nearest Neighbours 1]]: the first supervised algorithm
- [[machine-learning/03-working-with-data/03-train-val-test-splits|Train, validation and test splits]]: step 2, done properly
- [[machine-learning/05-model-evaluation/06-overfitting-and-regularization-1|Overfitting]]: what goes wrong when a model remembers instead of learning

## About this lesson
<!-- bite: d8db04ef-4326-41c6-bba8-ce1d676ec9e4 -->

**Level:** Beginner. Part 1 of 4 on the types of learning. **Covers:** what machine learning is, how to tell the types apart, supervised learning, classification and regression, samples, features and labels, and the steps of an ML project. **Source:** SSG 535 (Introduction to Machine Learning) class notes, 2025/2026 first semester. The class-note wording is kept as it was; the everyday picture, the Mama Put example, the pictures, the "seeing" bites and questions 5 and 6 were added.
