---
id: 09576e26-78b2-466a-a884-7d0482669284
---

# Recommendation Systems

A recommendation system guesses what a person will want next.

## Before you start
<!-- bite: 0259428d-79c4-432a-ba8c-5ee19a179dfc -->

You should know the dot product ([[machine-learning/07-linear-algebra-calculus-and-optimisation/01-linear-algebra/03-dot-product|The Dot Product]]) and what an embedding is ([[machine-learning/10-sequence-models-and-nlp/01-nlp-and-embeddings|NLP and Embeddings]]).

After this lesson you will be able to:

- measure how alike two users are with cosine similarity;
- predict a rating from similar users' ratings;
- score items from user and item vectors;
- explain the cold-start problem and how real systems handle it.

## What a recommendation system is
<!-- bite: b84f779f-387f-4c48-b2d5-0f9d5ba77fcd -->

A recommendation system is software that guesses which items a person will want next, out of a huge catalogue. It uses what you and people like you have watched, bought or liked. The "recommended for you" lists on Netflix, YouTube, Spotify and Jumia are all recommendation systems.

Next: the problem it solves, then the two main approaches.

## The problem
<!-- bite: f5283a55-3935-4bdd-951d-11689a3b7602 -->

Given a user and a catalog of items (products, videos, songs), predict which items the user will want. The scale is huge (millions of users × items) and the data is sparse (each user has interacted with a tiny fraction of items).

## Collaborative filtering — "users like you also liked"
<!-- bite: 65f3806a-5390-49ae-b5df-ea56ad3ee6f9 -->

The classic approach uses only the **interaction matrix** (who interacted with what), no knowledge of the items themselves:

- **User-based** — find users similar to you, recommend what they liked.
- **Item-based** — find items similar to ones you liked (similarity measured by *who* liked them, not their content).

The scalable version is **matrix factorization**: decompose the sparse user×item matrix into learned **embeddings** — a vector for each user and each item — such that a user's predicted rating for an item is the [[machine-learning/07-linear-algebra-calculus-and-optimisation/01-linear-algebra/03-dot-product|dot product]] of their vectors. Users and items that "go together" end up with aligned vectors. This is the same [[machine-learning/10-sequence-models-and-nlp/01-nlp-and-embeddings|embedding]] idea as everywhere else: represent things as vectors so similarity is geometry.

## Worked example 1: which user is most like you?
<!-- bite: 770ebdaf-b049-42de-ad5c-42c5926d494f -->

Three people rated the same three films from 1 to 5:

| | Film 1 | Film 2 | Film 3 |
| --- | --- | --- | --- |
| You | 5 | 3 | 4 |
| Ada | 4 | 3 | 5 |
| Ben | 1 | 5 | 2 |

**Cosine similarity** compares two rating vectors: their dot product divided by both lengths. 1 means the same taste; near 0 means unrelated.

$$
\cos(a, b) = \frac{a \cdot b}{\lVert a \rVert \, \lVert b \rVert}
$$

- You and Ada: $a \cdot b = 20 + 9 + 20 = 49$. Both lengths are $\sqrt{50}$, so $\cos = \frac{49}{50} = 0.98$.
- You and Ben: $a \cdot b = 5 + 15 + 8 = 28$. Ben's length is $\sqrt{1 + 25 + 4} = \sqrt{30}$, so $\cos = \frac{28}{\sqrt{50} \times \sqrt{30}} \approx \frac{28}{38.73} \approx 0.723$.

Ada is more like you: she rates highly what you rate highly.

## Seeing example 1
<!-- bite: 54b74169-3d99-4a2a-9539-ca4b6e46db8a -->

Ada's bars rise and fall with yours; Ben's go the other way.

![Ratings for three films: you 5, 3, 4; Ada 4, 3, 5; Ben 1, 5, 2. Cosine similarity with you: Ada 0.98, Ben 0.723.](../images/rs-ex1-cosine.svg)

## Worked example 2: predicting your rating
<!-- bite: 41754403-67ad-4415-839a-4d4fdc09156b -->

You haven't seen film 4. Ada rated it 5 and Ben rated it 2. Weight each rating by how similar that user is to you, from example 1:

$$
\hat{r} = \frac{0.98 \times 5 + 0.723 \times 2}{0.98 + 0.723} = \frac{6.346}{1.703} \approx 3.73
$$

A plain average would give 3.5. The weighted one leans towards Ada, whose taste matches yours. That is user-based collaborative filtering in one line.

## Seeing example 2
<!-- bite: a56b644d-dc91-4126-8b61-e5c8cd32c29c -->

The prediction lands nearer the more similar user's rating.

![On a 1 to 5 scale, Ben's rating 2 (weight 0.723) and Ada's rating 5 (weight 0.98) give a predicted rating of about 3.73 for you.](../images/rs-ex2-predict.svg)

## Worked example 3: scoring films with embeddings
<!-- bite: d48a1d17-16fe-451d-a555-4302934dc8fe -->

Matrix factorisation gives every user and every film a vector. Here each has two numbers, which you can read as "likes action" and "likes romance". Your vector is (1.2, 0.5). The predicted score for a film is the dot product:

- Action film (2, 0.1): $1.2 \times 2 + 0.5 \times 0.1 = 2.4 + 0.05 = 2.45$.
- Romance film (0.3, 1.8): $1.2 \times 0.3 + 0.5 \times 1.8 = 0.36 + 0.9 = 1.26$.

Recommend the action film: your vector points the same way as its vector, so the dot product is big. Real systems learn vectors with dozens of numbers that nobody names, but the arithmetic is the same.

## Seeing example 3
<!-- bite: 87ec3391-cd01-4bc5-bddb-5dfb44a47658 -->

Your arrow sits much closer to the action film's than to the romance film's.

![User vector (1.2, 0.5), action film (2, 0.1) and romance film (0.3, 1.8) drawn as arrows. Dot products: 2.45 with the action film, 1.26 with the romance.](../images/rs-ex3-dot-product.svg)

## Content-based filtering — "similar to what you liked"
<!-- bite: 7ef1f7f6-053e-4ef2-8f5d-87ea15a764ec -->

Recommend items whose *features* resemble items the user liked (genre, tags, text description embeddings). Doesn't need other users' data — good when you have rich item metadata.

## The cold-start problem
<!-- bite: 735923e1-24b5-4092-8c2b-50f0fd2798c7 -->

The defining challenge: a **new user** has no interaction history, and a **new item** has no interactions, so collaborative filtering has nothing to work with. Fixes: fall back to content-based (uses item features), use popularity as a default, or ask for initial preferences. Real systems are **hybrid** — blending collaborative + content-based to cover each other's weaknesses.

## Modern approaches
<!-- bite: b08dc06c-b355-4db0-9a88-4bed5a984647 -->

Production recommenders (YouTube, Netflix, TikTok) use **deep learning**: neural networks that learn user and item embeddings from many signals (watch time, context, sequence of recent actions), often a two-stage *candidate generation → ranking* pipeline. **Sequence models** ([[machine-learning/10-sequence-models-and-nlp/index|transformers]]) increasingly model the *order* of a user's actions to predict the next one.

## The feedback-loop caveat
<!-- bite: 77b5405f-7961-4817-b4fd-45a17e9f0ad5 -->

A subtle, important issue: recommenders **shape the behavior they then learn from**. Recommending an item makes it more likely to be clicked, which reinforces recommending it — creating filter bubbles and popularity bias, and making offline [[machine-learning/05-model-evaluation/index|evaluation]] deceptive (you only observe outcomes for items you *chose* to show). This is a real [[machine-learning/13-mlops/index|MLOps]]/monitoring concern, and a reason [[machine-learning/13-mlops/03-serving-and-monitoring|A/B testing on live traffic]] matters more here than offline metrics.

## Check your understanding
<!-- bite: 56b07fef-4eef-44e5-8655-10e24e43cfa6 -->

Try each one before you open the answer.

1. <!-- q: mcq id="fdaed373" -->
   "Users like you also liked this." Which approach is that?

   - [x] Collaborative filtering
   - [ ] Content-based filtering

   <details><summary>Answer</summary>

   Collaborative filtering. It uses only who interacted with what. Content-based filtering uses the items' own features.

   </details>

2. <!-- q: gap id="a7a0374b" answers="dot product|dot" -->
   Fill in the gap. In matrix factorization, a user's predicted rating for an item is the ___ of the user's vector and the item's vector.

   <details><summary>Answer</summary>

   The dot product. Users and items that go together end up with aligned vectors.

   </details>

3. <!-- q: mcq id="fb064da1" -->
   A brand-new user signs up with no history. Which are sensible fixes? Choose all that apply.

   - [x] Fall back to content-based recommendations
   - [x] Show popular items
   - [x] Ask for some starting preferences
   - [ ] Use collaborative filtering on their history

   <details><summary>Answer</summary>

   The first three. This is the cold-start problem: collaborative filtering has no history to work with.

   </details>

4. <!-- q: mcq id="705f3031" -->
   Why can offline evaluation of a recommender be misleading?

   - [ ] The data is too small
   - [x] You only see outcomes for items you chose to show, and recommendations shape the behaviour you then learn from
   - [ ] Recommenders can't be evaluated at all

   <details><summary>Answer</summary>

   The feedback loop. Showing an item makes clicks on it more likely, which reinforces it. A/B testing on live traffic matters more here.

   </details>

5. <!-- q: open id="e88cfe61" -->
   Why do real systems blend collaborative and content-based filtering?

   <details><summary>Answer</summary>

   Each covers the other's weakness. Collaborative filtering finds surprising "goes together" patterns but fails on new users and new items. Content-based filtering works from item features, so it handles cold start.

   </details>

## Check your understanding: worked problems
<!-- bite: 51443cbf-28db-4328-82f7-160a4a7c460d -->

Work each one out on paper first, then type your answer.

1. <!-- q: exact id="deba02e0" answer="1" accept="one" -->
   User X rated two films 1 and 2. User Y rated them 2 and 4. What is their cosine similarity?

   <details><summary>Answer</summary>

   1. $\frac{1 \times 2 + 2 \times 4}{\sqrt{5} \times \sqrt{20}} = \frac{10}{10} = 1$. Y's ratings are X's doubled, so they point the same way: the same taste.

   </details>

2. <!-- q: exact id="d4a73618" answer="5" accept="five" -->
   A user's vector is (3, 1) and a film's vector is (1, 2). What is the predicted score, their dot product?

   <details><summary>Answer</summary>

   5. $3 \times 1 + 1 \times 2 = 5$.

   </details>

3. <!-- q: exact id="32d116d6" answer="4" accept="four" -->
   Two users have similarities 0.8 and 0.2 to you. They rated a film 5 and 0. What is your similarity-weighted predicted rating?

   <details><summary>Answer</summary>

   4. $\frac{0.8 \times 5 + 0.2 \times 0}{0.8 + 0.2} = \frac{4}{1} = 4$.

   </details>

## Before moving on
<!-- bite: 44ea42f0-b24a-459f-b027-9c216cbd67d5 -->

A recommender learns from what people clicked in the past. **Next:** [[machine-learning/11-other-architectures/03-reinforcement-learning|Reinforcement Learning]], learning by trying actions and collecting rewards.

## Related
<!-- bite: bfc2e49b-efed-4c77-86dc-92aff435fbea -->
- [[machine-learning/10-sequence-models-and-nlp/01-nlp-and-embeddings|NLP & Embeddings]] — the embedding idea recommenders rely on
- [[ai-engineering/06-rag-and-embeddings/index|RAG & Embeddings]] — the same similarity-search machinery, applied
- [[machine-learning/13-mlops/03-serving-and-monitoring|Serving & Operations]] — A/B testing and feedback loops

## About this lesson
<!-- bite: 469b37ef-c617-452e-8b8f-aa89c92fe2f5 -->

**Level:** reference. **Covers:** from the roadmap.sh `machine-learning` roadmap. One of the highest-business-value ML applications — the engine behind "recommended for you," feeds, and product suggestions.

Three worked examples (cosine similarity, a weighted prediction, scoring with embeddings) and calculation questions were added; their numbers are asserted by `scripts/diagrams/ml_other_examples.py`.
