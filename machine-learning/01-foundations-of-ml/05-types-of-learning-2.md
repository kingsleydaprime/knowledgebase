---
id: 665df803-e609-43f2-a58f-c6f5f421b2e7
---

# Types of Learning 2: Unsupervised Learning

**Unsupervised learning is learning from input data alone: the algorithm is given no answers (outputs).**

## Before you start
<!-- bite: 726e717d-2b94-4d11-8748-bd9bb0acce59 -->

You should know what supervised learning is, and what samples, features and labels are, from [[machine-learning/01-foundations-of-ml/04-types-of-learning-1|Types of Learning 1]].

After this lesson you will be able to:

- say what makes a problem unsupervised, and why it is harder to check;
- name the three main jobs of unsupervised learning (finding groups, squeezing many columns into few, spotting the unusual) and give an example of each;
- work out the centre of a group of points by hand.

## What unsupervised learning is
<!-- bite: 0eaef7fd-26a9-4d85-a21f-2f788a94c93e -->

Supervised learning needs someone to write the answers down. But what if nobody did? That's unsupervised learning. In supervised learning we gave the algorithm the answers (outputs). In unsupervised learning we do not.

This uses only input data (known) and no known output data is given to the algorithm.

In other words: here is data, figure out what is going on!

### Examples

- Identifying the topics in a set of blog posts
- Segmenting customers into groups with similar preferences
- Detecting the abnormal access patterns to a website

## Think of it like this
<!-- bite: f6689906-7757-4a3c-a72f-4cd9ffd544a3 -->

Remember the child sorting toys in the last lesson? Let's look closer. Pour a big bag of mixed sweets on the table and ask a child to sort them. You don't tell them how. They might put the red ones together and the green ones together, or the chewy ones in one pile and the hard ones in another. Nobody told them the "right" piles: they found the groups themselves by looking at what's alike.

That's unsupervised learning. The computer gets the data with no answers, and finds the groups or patterns hiding in it.

**Where the picture stops working.** The child knows why the piles make sense. The computer doesn't: it groups things that are close in numbers, and it's your job to look at the groups afterwards and say what they mean ("ah, these are the office workers").

## Why it's needed: answers cost money
<!-- bite: 8a18c74a-6685-4746-ad1d-d1e0a8f8fb10 -->

Remember from part 1: every supervised example needed someone to write down the right answer. A person marked each email as spam. A doctor confirmed each tumour. That is slow and costs money, and for many questions nobody even knows the answer.

Mama Put has the same problem. She has a list of every order, who placed it and how many plates. Nobody has written "this customer is an office worker" next to any of them. If she wants to know **what kinds of customers she has**, there's no label column to learn from. She has only inputs.

So unsupervised learning doesn't predict an answer. It describes the data. It has three main jobs, and the next three bites take one each.

## Job 1: finding groups (clustering)
<!-- bite: 3ec1dbd1-9d9b-43b3-9383-cb9caee99215 -->

The first job is finding groups, where samples in one group are alike and samples in different groups are not. That's called **clustering**, and the groups are **clusters**.

Here are eight of Mama Put's regular customers. For each one we have two features: how many times a week they order, and how many plates they take each time.

| customer | orders per week | plates per order |
|---|---|---|
| 1 | 5 | 1 |
| 2 | 6 | 1 |
| 3 | 5 | 2 |
| 4 | 6 | 1 |
| 5 | 1 | 6 |
| 6 | 2 | 5 |
| 7 | 1 | 5 |
| 8 | 2 | 6 |

Before you look at the picture: can you see the two kinds of customer in the table?

## Seeing the two groups
<!-- bite: b7c36ea8-f03d-4a6b-a248-7bcca2d3c8cc -->

Plot each customer as a dot, and the groups jump out.

![Eight customers plotted with orders per week across and plates per order up. Four blue dots sit at the bottom right (many orders, one or two plates), circled as office workers with centre (5.5, 1.25). Four green dots sit at the top left (few orders, five or six plates), circled as families with centre (1.5, 5.5).](../images/ml-customer-groups.svg)

One group orders almost every day but takes one plate: call them **office workers**. The other orders once or twice a week but takes five or six plates: call them **families**. Notice that the algorithm didn't name them. We named them, after looking.

## The centre of a group
<!-- bite: b5f070c9-65c7-4307-9cb9-8ae3cbf0ac00 -->

The orange cross in each group is its **centre**: the average of its points. For the office workers:

- orders per week: $(5 + 6 + 5 + 6) \div 4 = 5.5$
- plates per order: $(1 + 1 + 2 + 1) \div 4 = 1.25$

The k-means algorithm in [[machine-learning/06-classical-ml/27-clustering-1|Clustering 1]] finds these centres by itself, by guessing centres and moving them to the average of their points again and again. Now Mama Put can do something useful with it: a "family pack" deal for one group, a quick lunch queue for the other.

That's the first job. The second one solves a different problem: too many columns.

## Job 2: squeezing many columns into a few (dimensionality reduction)
<!-- bite: 13cacde5-7ff7-432b-969a-6d49219c2a30 -->

Sometimes a dataset has far too many features to look at. The breast cancer dataset you'll meet in [[machine-learning/01-foundations-of-ml/09-the-ml-toolkit/index|lesson 09]] has **30** measurements for each tumour. You can't draw a chart with 30 directions.

But many of those 30 measurements move together: a bigger tumour has a bigger radius, a bigger area *and* a bigger perimeter, so they're repeating each other. Squeeze those into one new feature, "size", do the same for the others, and 30 columns can become 2 that you can plot on paper.

Each feature, each column, is called a **dimension**. So replacing many features with a few new ones that keep most of the information is called **dimensionality reduction**: fewer dimensions, fewer columns.

## Squeezing Mama Put's weather columns
<!-- bite: 60868088-b82e-4285-ab7d-659e5a85d6ee -->

For Mama Put: if she tracked 15 things about each day (rain, temperature, humidity, wind, cloud…), many of them are really "is the weather bad?" said in different ways. Squeezing them down gives the model fewer, cleaner inputs. The main method is PCA (principal component analysis), taught in [[machine-learning/06-classical-ml/30-dimensionality-reduction-pca|Dimensionality Reduction with PCA]].

The third job isn't about the whole dataset at all. It looks for the one sample that doesn't fit.

## Job 3: spotting the unusual (anomaly detection)
<!-- bite: f49057a9-92ee-484d-a3c6-c6b44ae7c762 -->

Sometimes one sample is far from all the others. That sample is called an **anomaly**, or an **outlier**, and finding such samples is called **anomaly detection**.

Here are ten of Mama Put's orders, by number of plates.

![A bar chart of ten orders by plates: 3, 2, 4, 3, 2, 3, 40, 3, 2 and 4. Nine bars are small and blue; order 7, at 40 plates, is tall and red and labelled "unusual: check it!"](../images/ml-anomaly-orders.svg)

## Reading the anomaly picture
<!-- bite: 70fee6e4-c75c-4cb8-af4f-5319375222e9 -->

Nine orders are 2 to 4 plates (about 2.9 on average). Order 7 is **40 plates**. Nobody labelled it "strange"; it just doesn't look like anything else. Maybe it's a party order, and she should call to confirm before cooking. Maybe it's someone tapping the wrong button. Either way, it's worth a look.

This is the same idea as the classic example "detecting the abnormal access patterns to a website": a bank flags a card used in Lagos and then in London ten minutes later, without anyone writing a rule for that exact case.

## The catch: how do you know it worked?
<!-- bite: d5025d84-153f-4308-900f-020f7eaad043 -->

All three jobs share one catch. In supervised learning you check the model against the real answers: "off by 6 plates". In unsupervised learning **there are no answers to check against**. That's what makes it harder.

If clustering says Mama Put has three customer groups instead of two, who is right? Nobody can say from the data alone. You judge it by:

1. **Does it make sense to a person?** "Office workers" and "families" are groups she recognises. A group that mixes everything is useless.
2. **Is it useful?** Does a family pack actually sell?
3. **Numbers that measure tightness**, like how close each point is to its centre (the elbow method in [[machine-learning/06-classical-ml/29-clustering-3|Clustering 3]]).

So unsupervised learning is often a **first look** at data: it tells you what's there, and then you decide what to predict. That's the hand-off to part 3. Unsupervised learning uses no answers and supervised uses all of them. What if you have a few?

## Check your understanding
<!-- bite: f594909c-460a-4def-aef5-9441f1a4b9e7 -->

Try each one before you open the answer.

1. <!-- q: mcq id="b6cb98ac" -->
   A shop gives you all its customers' purchases, with no labels, and asks you to find groups of similar customers. Which type of learning is this?

   - [ ] Supervised learning
   - [x] Unsupervised learning
   - [ ] Reinforcement learning

   <details><summary>Answer</summary>

   Unsupervised learning. We have only the inputs and no known outputs, so it is "here is data, figure out what is going on".

   </details>

2. <!-- q: exact id="ba32a5ac" answer="(3, 7)" accept="3,7|(3,7)|3, 7" -->
   A cluster holds three bukas plotted by (distance from campus in km, price of a plate in hundreds of naira): (2, 6), (3, 7) and (4, 8). What is its centre? Write it as (x, y).

   <details><summary>Answer</summary>

   (3, 7). The centre is the average of each feature: $(2 + 3 + 4) \div 3 = 3$ and $(6 + 7 + 8) \div 3 = 7$.

   </details>

3. <!-- q: mcq id="46d79d71" -->
   A phone company has 200 measurements about every customer, too many to study, and wants just 3 that keep most of the information. Which job of unsupervised learning is this?

   - [ ] Clustering
   - [x] Dimensionality reduction
   - [ ] Anomaly detection

   <details><summary>Answer</summary>

   Dimensionality reduction: replacing many features with a few new ones that keep most of the information.

   </details>

4. <!-- q: mcq id="c4ae97cf" -->
   A school's exam results are all between 35 and 80, except one student who scored 100 in every subject in one week after failing all year. Which job flags this?

   - [ ] Clustering
   - [ ] Dimensionality reduction
   - [x] Anomaly detection

   <details><summary>Answer</summary>

   Anomaly detection. The sample is far from all the others. It doesn't prove cheating; it says "look at this one".

   </details>

5. <!-- q: open id="1484c58e" -->
   Why is it harder to tell whether an unsupervised model did a good job than a supervised one?

   <details><summary>Answer</summary>

   In supervised learning you can compare the model's predictions with the real answers. In unsupervised learning there are no answers, so there's nothing to compare with. You judge the result by whether it makes sense to a person, whether it is useful, and by measures such as how tight the clusters are.

   </details>

6. <!-- q: open id="27fe333d" -->
   In your own words, what is the difference between supervised and unsupervised learning? Give one example of each.

   <details><summary>Answer</summary>

   Supervised learning learns from input/output pairs: we give the algorithm the inputs and the desired outputs, and it learns to produce the output for new inputs. For example, spam detection from emails marked spam or not spam. Unsupervised learning gets only the inputs, with no known outputs, and has to find the structure itself. For example, grouping customers with similar preferences.

   </details>

## Before moving on
<!-- bite: a24ad0e5-8f9b-4a73-81b1-94cc7c134fe7 -->

Unsupervised learning gets inputs only, no answers. Its three main jobs are clustering (finding groups), dimensionality reduction (many columns into a few) and anomaly detection (spotting the unusual). Because there are no answers, you judge it by whether the result makes sense and is useful.

**Next:** [[machine-learning/01-foundations-of-ml/06-types-of-learning-3|Types of Learning 3: Semi-Supervised and Self-Supervised Learning]]. Between "all the answers" and "no answers" there's a middle ground, and it's how today's chatbots learned to write.

## Related
<!-- bite: 253ba70a-176f-4798-ae87-764b8bba4363 -->

- [[machine-learning/06-classical-ml/27-clustering-1|Clustering 1]]: k-means, worked step by step
- [[machine-learning/06-classical-ml/30-dimensionality-reduction-pca|Dimensionality Reduction with PCA]]: squeezing columns, done properly
- [[machine-learning/01-foundations-of-ml/04-types-of-learning-1|Types of Learning 1]]: supervised learning, for comparison

## About this lesson
<!-- bite: 365f559d-d222-4760-8faa-31427e974039 -->

**Level:** Beginner. Part 2 of 4 on the types of learning. **Covers:** unsupervised learning, clustering with a centre worked by hand, dimensionality reduction, anomaly detection, and why unsupervised results are hard to check. **Source:** the definition and examples in "What unsupervised learning is" are from the SSG 535 class notes, 2025/2026 first semester, kept word for word; the rest was added to give it the same depth as supervised learning.
