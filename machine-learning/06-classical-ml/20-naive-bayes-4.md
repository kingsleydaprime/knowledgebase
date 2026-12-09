---
id: e0702884-1b91-47a9-a702-fe4533fe4a29
---

# Naive Bayes 4: The Spam Filter in scikit-learn

Naive Bayes 3 did the counting and multiplying by hand. But how do you do it in code? Two scikit-learn classes do it.

## Before you start
<!-- bite: b3fdad99-d47e-4c0a-930a-16f82a67a1ee -->

Read [[machine-learning/06-classical-ml/19-naive-bayes-3|Naive Bayes 3]] first. You need Python with scikit-learn installed (`pip install scikit-learn`).

After this lesson you will be able to:

- list the five steps of a multinomial naive Bayes project;
- build the spam filter in scikit-learn and read every line of it;
- say where multinomial naive Bayes shines and where it falls short.

## What the code does
<!-- bite: 916d7d27-f743-4c4e-a7aa-221975cba470 -->

Naive Bayes 3 did the counting and multiplying by hand. scikit-learn does the same two jobs with two classes: `CountVectorizer` turns text into word counts, and `MultinomialNB` learns the probabilities and multiplies them. Its answers match the hand ones.

Next: the five-step procedure, then the code.

## The five-step procedure
<!-- bite: 616d0ae6-a9d1-4dd1-9b6f-8e46e272afee -->

Every multinomial naive Bayes project follows the same five steps:

1. **Load data**: gather labelled text messages.
2. **Vectorize text**: convert the words into counts (the bag of words).
3. **Train model**: work out the word probabilities for each class.
4. **Predict new**: classify emails the model has never seen.
5. **Evaluate**: check how often the predictions are right (the accuracy score).

Steps 1 to 4 are what we just did by hand. The code below does them with scikit-learn.

## The code, part 1: data and vectorizer
<!-- bite: 3d43c74d-0647-4e6c-82a8-62091b2147a6 -->

```python
from sklearn.feature_extraction.text import CountVectorizer
from sklearn.naive_bayes import MultinomialNB

# 1. Training dataset: the six emails and their labels
emails = [
    "Win free cash prize now",
    "Claim your free money today",
    "Meeting scheduled for tomorrow morning",
    "Project report attached for review",
    "Urgent free bonus offer inside",
    "Lunch with team at noon",
]
labels = ["Spam", "Spam", "Normal", "Normal", "Spam", "Normal"]

# 2. Convert text into a word count matrix (bag of words)
vectorizer = CountVectorizer()
X_train = vectorizer.fit_transform(emails)
```

`X_train` is a table of 6 rows (one per email) and 27 columns (one per vocabulary word), the same bag of words we described by hand.

## The code, part 2: train and predict
<!-- bite: aba59df3-c7ac-45fb-a032-0ea83e281e39 -->

```python
# 3. Create and train the multinomial naive Bayes model
model = MultinomialNB()          # alpha=1 by default: add-one smoothing
model.fit(X_train, labels)

# 4. Predict the category of new, unseen emails
new_emails = ["Free cash bonus", "Tomorrow project meeting"]
X_new = vectorizer.transform(new_emails)
print(model.predict(X_new))
print(model.predict_proba(X_new).round(3))
```

Expected output:

```text
['Spam' 'Normal']
[[0.059 0.941]
 [0.889 0.111]]
```

The probability columns are in alphabetical order, Normal then Spam, so 0.941 and 0.889 are the same numbers we got by hand. The original slide's version trained on only four emails, but the steps are the same.

## Seeing the code, stage by stage
<!-- bite: 992cf7a2-6fe7-44ed-ad2f-6e30aa634b25 -->

![The scikit-learn code, stage by stage. Six labelled emails go into CountVectorizer, which turns them into a table of 6 rows by 27 word counts. MultinomialNB.fit counts each word per class and adds 1. For new emails, transform makes their counts with the same 27 columns, and predict gives Spam for Free cash bonus with probability 0.941 and Normal for Tomorrow project meeting with probability 0.889, the same as by hand](../images/sweep-nb4-pipeline.svg)

The four steps of the code as four stages. `CountVectorizer` turns the six emails into a 6 × 27 table of counts, `fit` counts each word per class and adds 1, and `predict` gives the same answers as the hand working: Spam with 0.941 and Normal with 0.889.

## A layman's guide to the code
<!-- bite: 8bbbdb3b-11b8-48f5-b70b-6fd2938898e8 -->

If the code looks like plenty, here are the three lines that do the real work, in plain words:

1. **`CountVectorizer()`**: "Build a dictionary and tally every word."
2. **`model.fit(X_train, labels)`**: "Study past emails to learn spam clues."
3. **`model.predict(X_new)`**: "Score new emails and pick the winner."

Notice that we call `vectorizer.transform` on the new emails, not `fit_transform`. The dictionary was built from the training emails, and new emails must be counted with that same dictionary, or the columns won't line up. A word the dictionary has never seen, like "bonus" would be if it were missing from training, is simply ignored.

## Why multinomial naive Bayes shines
<!-- bite: d5eef3b0-3efa-4a47-a787-0868b8700fb7 -->

1. **Blazing fast**: it trains in milliseconds, even on huge text datasets, because training is only counting.
2. **Simple maths**: it relies purely on word counts and basic probability.
3. **Low data need**: it works reliably even with small training sets, like our six emails.
4. **Easy baseline**: it is the ideal first model for any text classification task. Build it first, then see whether a fancier model actually beats it.

## Where it falls short
<!-- bite: 48b88e14-2236-4824-9cba-3393e86c6f76 -->

The same simplicity has a price. The bag of words throws away word order, so "not good" and "good" look almost the same, and sarcasm sails right past it. The naive assumption also makes the exact probabilities too confident, as Naive Bayes 1 warned: trust which class wins more than the exact 0.941. When order and meaning matter, you need the [[machine-learning/10-sequence-models-and-nlp/01-nlp-and-embeddings|embeddings and sequence models]] that came later.

## Check your understanding
<!-- bite: eee5379c-0c93-43bf-84b2-6f6ab22d8bd3 -->

Try each one before you open the answer.

1. <!-- q: open id="af2d74c1" -->
   After training, you call `vectorizer.fit_transform(new_emails)` on new emails instead of `vectorizer.transform(new_emails)`. What goes wrong?

   <details><summary>Answer</summary>

   `fit_transform` builds a new dictionary from the new emails, so their columns no longer match the words the model was trained on. The new emails must be counted with the training dictionary, which is what `transform` does.

   </details>

2. <!-- q: mcq id="f5c28b0c" -->
   Which line turns the training emails into word counts and learns the vocabulary?

   - [x] `vectorizer.fit_transform(emails)`
   - [ ] `model.predict(X_new)`
   - [ ] `vectorizer.transform(new_emails)`

   <details><summary>Answer</summary>

   `fit_transform` on the training emails. It learns the vocabulary (fit) and counts the words (transform). New emails use `transform` only, so they are counted with the same vocabulary.

   </details>

3. <!-- q: exact id="fd8267ee" answer="0.941" accept="94.1%" -->
   `model.classes_` is `['Normal' 'Spam']` and `model.predict_proba(X_new)` prints `[[0.059 0.941]]`. What is the probability that the email is spam?

   <details><summary>Answer</summary>

   0.941. The columns follow `classes_`, so the first number is Normal and the second is Spam.

   </details>

## Before moving on
<!-- bite: cc17bf7b-6a62-4879-8055-3cd9e2eec29e -->

Turn text into a bag of words, take P(Class) from how common each class is, take P(word | Class) with add-one smoothing, multiply, and the bigger score wins. In scikit-learn that is `CountVectorizer` then `MultinomialNB`.

**Next:** [[machine-learning/06-classical-ml/21-bayesian-networks-1|Bayesian Networks 1]]. Naive Bayes treats every word as unconnected. A Bayesian network goes further and draws how the variables are connected to each other.

## About this lesson
<!-- bite: d5163e1b-e7f0-480c-b531-f1d5a56e749e -->

**Level:** Intermediate. Part 4 of 4 on naive Bayes. **Covers:** the five-step procedure, the scikit-learn code with a line-by-line guide, and where multinomial naive Bayes shines and falls short. **Source:** the class slides "Multinomial Naïve Bayes: Concept, Dataset, Step-by-Step Procedure & Python Implementation". The slides give the five steps and the code; the expected output and the code run on all six emails were added. Split from the longer lesson on 2026-12-04, so each part fits one sitting.
