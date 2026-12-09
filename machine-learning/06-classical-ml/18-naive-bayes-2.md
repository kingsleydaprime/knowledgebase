---
id: 8f586509-f318-49ab-ae86-bb24fddf91a2
---

# Naive Bayes 2: Multinomial Naive Bayes and the Bag of Words

Naive Bayes 1 named three kinds. But how does the one for text actually work? It counts words.

## Before you start
<!-- bite: 5212160d-60b4-436c-b105-7836dc505fe0 -->

Read [[machine-learning/06-classical-ml/17-naive-bayes-1|Naive Bayes 1]] first, so the naive assumption and scoring a class are familiar.

After this lesson you will be able to:

- say what multinomial naive Bayes is and where it is used;
- use its terms: class, vocabulary, bag of words;
- turn a short message into a bag of words by hand.

## What multinomial naive Bayes is
<!-- bite: 1d3c8a02-fffc-4b9f-b358-c8b514280637 -->

Multinomial naive Bayes is a **word frequency counter** joined to the **Bayes probability rule**. It counts how often each word appears in each category of text. Then, when a new message comes in, it uses those past word clues to predict which category the message belongs to.

Remember the "naive" part from Naive Bayes 1? Here it means the model treats every word as completely independent of the others. "Free" and "cash" are just two separate clues, even though they love to appear together in spam. That is not true of real language, but the model still works well, and it makes the maths very simple.

In Naive Bayes 1 we only named MultinomialNB in a table. In this lesson we open it up and build a spam filter with it by hand, one step at a time.

## Where you meet it every day
<!-- bite: feafe593-24d0-4b5f-a241-4fc6be73326e -->

You have used this model today without knowing it. Anywhere text has to be sorted into a few categories, multinomial naive Bayes is a natural first choice:

1. **Spam filtering**: it blocks junk emails automatically.
2. **Sentiment analysis**: it tells happy reviews from angry ones.
3. **News tagging**: it sorts articles into Sports, Tech, Politics and so on.
4. **Ticket routing**: it sends each customer support message to the right team.

All four are the same job: read some text, count the words, pick a category. We'll carry one of them through the whole lesson, the spam filter.

## Terms used in multinomial naive Bayes
<!-- bite: 30943f52-0c65-47e7-94c5-24408ae9174d -->

A few words come up again and again in this lesson. But what do they mean?

1. **Class**: This is also called a **category** or **label**. It is the group we want to put a message into, like Spam or Normal.
2. **Vocabulary**: This is the list of every different word that appears in the training messages. Each word is counted once, however many times it appears.
3. **Bag of words**: This is a way of turning a sentence into numbers by counting how many times each vocabulary word appears in it. The order of the words is thrown away, like pouring the words into a bag.
## Three more terms: prior, likelihood and smoothing
<!-- bite: aa232e0c-66a3-4e31-accd-cae7e69bf896 -->

The last three terms are the ones the maths is built from. But what are they?

4. **Prior**: This is written **P(Class)**. It is how common a class is overall, before we read the message. If 3 of 6 training emails are spam, the prior for Spam is 3/6.
5. **Likelihood of a word**: This is written **P(word | Class)**, read "the probability of the word given the class". It is how likely that word is to appear in messages of that class.
6. **Add-one smoothing**: This is also known as **Laplace smoothing**. It means adding 1 to every word count before working out probabilities, so that a word the model has never seen in a class doesn't get a probability of zero.

## The sample dataset
<!-- bite: 30f0e538-08e2-4798-8d42-e8d7d13a225b -->

Here are the six emails our spam filter will learn from. Three are spam and three are normal.

| ID | Message text | Category |
| --- | --- | --- |
| 1 | "Win free cash prize now" | Spam |
| 2 | "Claim your free money today" | Spam |
| 3 | "Meeting scheduled for tomorrow morning" | Normal |
| 4 | "Project report attached for review" | Normal |
| 5 | "Urgent free bonus offer inside" | Spam |
| 6 | "Lunch with team at noon" | Normal |

Look at the word "free". It appears in all three spam emails and in none of the normal ones. You can already guess that "free" will be a strong spam clue. The model is going to turn that guess into a number.

But a computer can't count clues in a sentence until the sentence is numbers. That is the next step.

## Seeing the six emails
<!-- bite: d920f774-dffe-4cdd-8a03-9311fea65810 -->

![The six training emails sorted by class. The three spam emails each contain the word free; none of the three normal emails does. Each email has 5 words, so each class holds 15 words, and the six emails use 27 different words between them](../images/sweep-nb2-dataset.svg)

The same six emails, sorted by class. "Free" is in every spam email and in no normal one. Each class has 15 words, and the six emails use 27 different words between them.

## Bag of words: turning text into numbers
<!-- bite: 8ea80bbe-aeee-4f8a-8b08-d926d349756c -->

To turn text into numbers, we list the vocabulary as columns and count how many times each word appears in each message. Here is the idea on two short phrases, using four of the vocabulary words:

| Email phrase | free | cash | meeting | tomorrow |
| --- | --- | --- | --- | --- |
| "Win free cash" | 1 | 1 | 0 | 0 |
| "Meeting tomorrow" | 0 | 0 | 1 | 1 |

Each message becomes one row of counts. "Win" is also in the vocabulary; it just isn't shown here.

For our six emails, the vocabulary has **27 different words**, so every email becomes a row of 27 counts. Every email has 5 words, so the three spam emails hold **15 words** in total, and so do the three normal ones. Remember these three numbers, 27, 15 and 15. We'll use them in every probability we work out.

## Seeing a bag of words
<!-- bite: a9706d46-f7fd-4b12-8bbc-1b695fce3ff6 -->

![Bag of words, stage by stage. The phrase Win free cash is split into its words, then each word adds 1 to its own column, giving the row 1, 1, 1, 0, 0 for win, free, cash, meeting, tomorrow. The phrase Meeting tomorrow gives 0, 0, 0, 1, 1. With the full vocabulary every email becomes a row of 27 counts](../images/sweep-nb2-bag-of-words.svg)

One phrase at a time: split it into words, then add 1 to each word's column. "Win free cash" becomes 1, 1, 1, 0, 0 and "Meeting tomorrow" becomes 0, 0, 0, 1, 1. The order of the words is lost; only the counts stay.

## Check your understanding
<!-- bite: 14edf27e-f10a-4548-8d7c-64c236190cd4 -->

Try each one before you open the answer.

1. <!-- q: gap id="e50fdad6" answers="bag of words|bag-of-words" -->
   Fill in the gap. Turning a sentence into a row of word counts, ignoring the order of the words, is called a ___.

   <details><summary>Answer</summary>

   A bag of words. Each vocabulary word gets a column, and the row holds how many times each word appears.

   </details>

2. <!-- q: exact id="985bf4ce" answer="3" accept="three" -->
   Two training messages are "buy now" and "buy it now". How many different words are in the vocabulary?

   <details><summary>Answer</summary>

   3: buy, now and it. A word that appears in several messages is still one column.

   </details>

3. <!-- q: gap id="3d94d368" answers="1;2;0" -->
   Fill in the gaps. The vocabulary is cash, free, meeting, in that order. The message "free free cash" becomes the row of counts (___, ___, ___).

   <details><summary>Answer</summary>

   (1, 2, 0). cash appears once, free twice and meeting not at all. The order of the words in the message is thrown away.

   </details>

## Before moving on
<!-- bite: 84856225-7e22-4534-83a5-eb46860057d4 -->

Multinomial naive Bayes classifies text by counting words. First every message becomes a bag of words: one count per vocabulary word, with the word order thrown away. For the six emails that is 27 vocabulary words, and 15 words in each class.

**Next:** [[machine-learning/06-classical-ml/19-naive-bayes-3|Naive Bayes 3]]. With the counts ready, next we turn them into probabilities and classify emails by hand.

## About this lesson
<!-- bite: fe371e5b-d910-477b-98b8-5c3bfa933fa8 -->

**Level:** Intermediate. Part 2 of 4 on naive Bayes. **Covers:** what multinomial naive Bayes is, where it is used, its terms, the sample dataset and the bag of words. **Source:** the class slides "Multinomial Naïve Bayes: Concept, Dataset, Step-by-Step Procedure & Python Implementation". Split from the longer lesson on 2026-12-04, so each part fits one sitting.
