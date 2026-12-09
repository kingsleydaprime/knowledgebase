---
id: bde5f47a-d397-4fc6-9e0a-863659c175eb
---

# Naive Bayes 3: Classifying Emails by Hand

Naive Bayes 2 turned emails into word counts. But how do the counts classify a new email? We multiply probabilities, by hand.

## Before you start
<!-- bite: b8769bf6-bf97-47f3-b6ed-7e9bbf739041 -->

Read [[machine-learning/06-classical-ml/18-naive-bayes-2|Naive Bayes 2]] first: you need the six emails and the numbers 27, 15 and 15.

After this lesson you will be able to:

- work out a class's prior and a word's likelihood with add-one smoothing;
- score a message for each class and turn the scores into a probability;
- handle a repeated word and a word the model has never seen.

## What classifying by hand means
<!-- bite: 45938e60-1d12-4c38-82f6-178cdfa68ff9 -->

Naive Bayes 2 turned the six emails into word counts. Now the counts become two kinds of probability, and multiplying them classifies a new email. We do it for four emails, exactly the way the model does.

Next: the formula in words, then the steps.

## The core formula, in words first
<!-- bite: bfe6659b-cbfa-408c-9d6e-fe044ecd4438 -->

To score a message for one class, multiply how common the class is by how likely each word in the message is in that class. Do this for every class, and the class with the bigger score wins.

$$
\text{score(Class)} = P(\text{Class}) \times P(\text{word}_1 \mid \text{Class}) \times P(\text{word}_2 \mid \text{Class}) \times \dots
$$

There are just two kinds of number in it:

1. **P(Class)** tells you how common the category is overall.
2. **P(word | Class)** tells you how likely each word is to appear in that category.

Multiplying the word probabilities together is exactly the naive assumption at work. We can only multiply them like this because we pretend each word is independent of the others.

## Seeing the formula at work
<!-- bite: 9fdc5e28-fb68-4ba8-b7be-1b1271da245b -->

![A naive Bayes score built stage by stage, with small made-up numbers. Both classes start at their prior, 0.5. Class A is multiplied by 0.8 for feature 1 and 0.5 for feature 2, giving 0.4 then 0.2. Class B is multiplied by 0.2 and 0.5, giving 0.1 then 0.05. The bigger score wins; dividing each by the total, 0.25, turns them into probabilities 0.8 and 0.2](../images/sweep-nb-score-chain.svg)

The picture from Naive Bayes 1, with small made-up numbers: start at the prior, multiply by one factor per word, and the class with the bigger score wins. Here the factors will be word likelihoods.

## Step 1: how common each class is
<!-- bite: c9ab1233-c6f7-4e7b-b30e-8de88aea5c6f -->

Three of the six emails are spam and three are normal, so:

$$
P(\text{Spam}) = \frac{3}{6} = 0.5 \qquad P(\text{Normal}) = \frac{3}{6} = 0.5
$$

The two classes are equally common, so the prior won't push the decision either way. The words will decide it.

## Seeing the priors
<!-- bite: da356024-33ef-4b0f-aa17-fd3f9807a8c4 -->

![Step 1, the priors. Of the six training emails, 3 are spam and 3 are normal, so P(Spam) = 3/6 = 0.5 and P(Normal) = 3/6 = 0.5. Equal priors, so the words alone decide](../images/sweep-nb3-priors.svg)

Three spam emails and three normal ones: each prior is $3/6 = 0.5$.

## Step 2: how likely each word is in each class
<!-- bite: 6bebc2ff-be9f-4592-bbce-92f55a9bd735 -->

With add-one smoothing, the likelihood of a word in a class is its count in that class plus 1, divided by the class's total words plus the vocabulary size:

$$
P(\text{word} \mid \text{Class}) = \frac{\text{count of word in Class} + 1}{\text{total words in Class} + \text{vocabulary size}}
$$

For both classes the bottom is 15 + 27 = **42**. Now the counts we need for a new email, "Free cash bonus":

| Word | Count in Spam | P(word \| Spam) | Count in Normal | P(word \| Normal) |
| --- | --- | --- | --- | --- |
| free | 3 | (3 + 1)/42 = 4/42 | 0 | (0 + 1)/42 = 1/42 |
| cash | 1 | (1 + 1)/42 = 2/42 | 0 | 1/42 |
| bonus | 1 | (1 + 1)/42 = 2/42 | 0 | 1/42 |

## Seeing add-one smoothing
<!-- bite: 33af0c99-f9f9-4df0-bc54-2bd0b8b15d14 -->

![Step 2, add-one smoothing, for the words of Free cash bonus. Each bar is a word count plus 1, out of 15 + 27 = 42. In Spam: free 3 + 1 = 4, cash 1 + 1 = 2, bonus 1 + 1 = 2. In Normal all three counts are 0, so each is 0 + 1 = 1. Without the added 1, P(free given Normal) would be 0/15 = 0 and the whole Normal score would be 0](../images/sweep-nb3-smoothing.svg)

Each bar is a word's count in the class plus the added 1, out of 42. In Spam, "free" is $3 + 1 = 4$; in Normal every one of the three words is $0 + 1 = 1$. Without the 1, those Normal bars would be 0.

## Why we add one
<!-- bite: 9ddeb4e5-fa90-4b49-a2df-abe4ce70e7e6 -->

Look at the Normal column above. "Free" never appears in a normal email, so without smoothing P(free | Normal) would be 0/15 = 0. Then the whole Normal score becomes zero, because anything multiplied by zero is zero.

That sounds fine for spam, but think about a real email from your boss saying "Feel free to join the meeting". One unseen word would wipe out every other clue, and "meeting" would count for nothing. Adding 1 to every count means no word is ever impossible, just unlikely. That is the whole job of add-one smoothing.

## Step 3: scoring "Free cash bonus"
<!-- bite: abfe2eb1-1486-4c8f-b41a-37cc920b055a -->

Now multiply, class by class:

$$
\text{score(Spam)} = 0.5 \times \frac{4}{42} \times \frac{2}{42} \times \frac{2}{42} = 0.5 \times \frac{16}{42^3}
$$

$$
\text{score(Normal)} = 0.5 \times \frac{1}{42} \times \frac{1}{42} \times \frac{1}{42} = 0.5 \times \frac{1}{42^3}
$$

Before you read on: which class wins, and by how much?

The 0.5 and the 42³ are the same on both sides, so all that matters is 16 against 1. **Spam wins, 16 to 1.** To turn the scores into a probability, divide one score by the total:

$$
P(\text{Spam} \mid \text{"Free cash bonus"}) = \frac{16}{16 + 1} \approx 0.941
$$

## Seeing the clues side by side
<!-- bite: 535967c6-e91d-4703-8532-1d7289617eb2 -->

The picture shows each word's likelihood in 42nds. Every word in the email is more likely in spam than in normal mail, and "free" most of all. Multiplying the three gives 16 for Spam and 1 for Normal.

![Word likelihoods for the email Free cash bonus, in 42nds: free is 4 out of 42 in Spam and 1 out of 42 in Normal; cash and bonus are 2 out of 42 in Spam and 1 out of 42 in Normal; multiplied together, Spam scores 16 times higher than Normal.](../images/mnb-free-cash-bonus.svg)

## Step 4: scoring "Tomorrow project meeting"
<!-- bite: 1d334722-67ce-4e3d-8ead-91189c853608 -->

Now an email that should be normal. "Tomorrow", "project" and "meeting" each appear once in the normal emails and never in spam:

$$
\text{score(Spam)} = 0.5 \times \frac{1}{42} \times \frac{1}{42} \times \frac{1}{42} \qquad \text{score(Normal)} = 0.5 \times \frac{2}{42} \times \frac{2}{42} \times \frac{2}{42}
$$

That is 1 against 8, so **Normal wins**, with probability 8/9 ≈ 0.889.

Next: two more messages, each with a twist.

## Worked example 3: a repeated word
<!-- bite: 64e49c60-8ba5-4ff5-8536-baf87a19d28f -->

"Free free meeting". In a bag of words, "free" has a count of 2, so its likelihood is multiplied in **twice**. Working in 42nds:

$$
\text{Spam: } \tfrac{4}{42} \times \tfrac{4}{42} \times \tfrac{1}{42} \to 4 \times 4 \times 1 = 16 \qquad \text{Normal: } \tfrac{1}{42} \times \tfrac{1}{42} \times \tfrac{2}{42} \to 1 \times 1 \times 2 = 2
$$

The 0.5 priors and the $42^3$ are the same on both sides, so they cancel. Spam wins 16 to 2, a probability of $\frac{16}{18} \approx 0.889$. "Meeting" points to Normal, but a doubled "free" outweighs it.

## Seeing example 3
<!-- bite: e478eb48-a4b1-4298-8f7e-a15add56988c -->

The rows show the word factors in 42nds. "free" appears twice in each row.

![Free free meeting, in 42nds: Spam is 4 × 4 × 1 = 16 and Normal is 1 × 1 × 2 = 2, so spam wins with probability 16/18 ≈ 0.889.](../images/nb2-ex3-repeated-word.svg)

## Worked example 4: a word the model has never seen
<!-- bite: 2d1ca89b-981f-47b8-8961-ef9fd75f1dea -->

"Hello free lunch". "Hello" is not in the 27-word vocabulary, so the vectorizer has no column for it and it is simply skipped. Smoothing is for words the model knows but never saw in a class; an unknown word plays no part at all.

That leaves "free" (4 in Spam, 1 in Normal) and "lunch" (0 in Spam, 1 in Normal, so 1 and 2 in 42nds):

$$
\text{Spam: } 4 \times 1 = 4 \qquad \text{Normal: } 1 \times 2 = 2
$$

Spam wins with probability $\frac{4}{4 + 2} = \frac{2}{3} \approx 0.667$. That is a much weaker call than "Free cash bonus" (0.941), because "lunch" pulls the other way.

## Seeing example 4
<!-- bite: 02fd2879-1ee0-4fd0-bb67-27e5f3da7302 -->

Only the two known words count.

![Hello free lunch: hello is not in the vocabulary, so it is skipped. In 42nds, Spam is 4 × 1 = 4 and Normal is 1 × 2 = 2, so spam wins with probability 2/3.](../images/nb2-ex4-unknown-word.svg)

Okay!!! You have just done everything the model does when it trains and predicts. Counting is training, and multiplying is predicting. Now let's see the same thing as code.

## Check your understanding
<!-- bite: 06d910c1-c02e-4865-9352-5af6375d9ad6 -->

Try each one before you open the answer.

1. <!-- q: mcq id="3d30a74b" -->
   Which of these is P(Class) in multinomial naive Bayes?

   - [x] How common the category is overall
   - [ ] How likely a word is to appear in that category
   - [ ] How many words are in the vocabulary

   <details><summary>Answer</summary>

   How common the category is overall. It is the prior, worked out before reading the message.

   </details>

2. <!-- q: exact id="185941d2" answer="0.1" accept="1/10|3/30" tolerance="0.001" -->
   With add-one smoothing, a word appears 2 times in the Sport class. The Sport class has 10 words in total, and the vocabulary has 20 words. What is P(word | Sport)?

   <details><summary>Answer</summary>

   (2 + 1) / (10 + 20) = 3/30 = 0.1.

   </details>

3. <!-- q: mcq id="665e93fc" -->
   Why does multinomial naive Bayes add 1 to every word count?

   - [ ] To make the model train faster
   - [x] So a word never seen in a class doesn't make that class's whole score zero
   - [ ] To count the word order

   <details><summary>Answer</summary>

   Without it, an unseen word gets probability 0, and multiplying by 0 wipes out every other clue for that class.

   </details>

4. <!-- q: open id="f3c57b84" -->
   The model multiplies P(free | Spam) by P(cash | Spam). Which assumption makes that multiplication allowed, and is the assumption true for real emails?

   <details><summary>Answer</summary>

   The naive assumption: every word is independent of the others once we know the class. It isn't true, because words like "free" and "cash" tend to appear together, but the model still classifies well.

   </details>

## Check your understanding: worked problems
<!-- bite: d4d159ff-0db8-4a82-b230-e410c098fcf6 -->

Work each one out on paper first, then type your answer.

1. <!-- q: mcq id="07d946b0" -->
   A spam filter learned from these four messages, with add-one smoothing. The vocabulary has 8 words, and each class has 6 words in total.

   | Message | Class |
   | --- | --- |
   | "buy cheap now" | Spam |
   | "cheap cheap deal" | Spam |
   | "see you soon" | Normal |
   | "call you now" | Normal |

   Which class does it give the new message "cheap call"?

   - [x] Spam
   - [ ] Normal

   <details><summary>Answer</summary>

   Spam. Both priors are 2/4 = 0.5, and the bottom of every likelihood is 6 + 8 = 14. Spam: cheap (3 + 1)/14, call (0 + 1)/14, so the words give 4 × 1 = 4. Normal: cheap (0 + 1)/14, call (1 + 1)/14, so 1 × 2 = 2. Spam wins, 4 to 2.

   </details>

2. <!-- q: exact id="6b7540cf" answer="0.666667" accept="2/3|4/6" sigfigs="2" -->
   A message's word scores come out as 4 parts for Spam and 2 parts for Normal, and both classes have the same prior. What is the probability that the message is spam?

   <details><summary>Answer</summary>

   4 / (4 + 2) = 2/3 ≈ 0.67.

   </details>

3. <!-- q: exact id="5e07c3a9" answer="0.9" accept="9/10|18/20" -->
   A spam filter uses add-one smoothing. The vocabulary has 10 words and each class has 8 words in total, so every likelihood is (count + 1)/18. "win" appeared 2 times in spam and 0 times in normal mail. "now" appeared once in each. The priors are equal. What is the probability that "win win now" is spam?

   <details><summary>Answer</summary>

   0.9. In 18ths, Spam: win 3, win 3, now 2, so $3 \times 3 \times 2 = 18$. Normal: win 1, win 1, now 2, so $1 \times 1 \times 2 = 2$. $\frac{18}{18 + 2} = 0.9$.

   </details>

4. <!-- q: exact id="c1d84f72" answer="0.5" accept="1/2" -->
   Only 25% of emails are spam. For a message, the word factors multiply to 6 parts for Spam and 2 parts for Normal. What is the probability that it is spam?

   <details><summary>Answer</summary>

   0.5. Spam: $0.25 \times 6 = 1.5$. Normal: $0.75 \times 2 = 1.5$. The words favour spam 3 to 1, but normal mail is 3 times as common, so it's an exact tie: $\frac{1.5}{3} = 0.5$.

   </details>

## Before moving on
<!-- bite: ae621adf-7908-4394-9ab2-2af571c1c79b -->

You're done when you can take a small table of labelled messages, count the words in each class, and classify a new message by hand with add-one smoothing.

The short version: take P(Class) from how common each class is, take P(word | Class) as (count + 1) / (class words + vocabulary size), multiply, and the bigger score wins. A repeated word counts once per time it appears; a word outside the vocabulary is skipped.

**Next:** [[machine-learning/06-classical-ml/20-naive-bayes-4|Naive Bayes 4]]. The same steps, as scikit-learn code.

## About this lesson
<!-- bite: 20756322-c230-484b-a5ba-ecb83ad278ad -->

**Level:** Intermediate. Part 3 of 4 on naive Bayes. **Covers:** priors and word likelihoods with add-one smoothing, and a spam filter classified by hand (four messages, including a repeated word and an unknown word). **Source:** the class slides "Multinomial Naïve Bayes: Concept, Dataset, Step-by-Step Procedure & Python Implementation". The slides give the formula and the steps; the hand calculation with add-one smoothing was added so the numbers can be followed. The pictures are asserted by `scripts/diagrams/machine_learning.py` (the 4/42, 2/42 and 16-to-1 numbers) and `scripts/diagrams/ml_more_examples_2.py` (examples 3–4). Split from the longer lesson on 2026-12-04, so each part fits one sitting.
