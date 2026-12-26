---
id: 2ee00738-ba08-4104-8c67-6e6630363862
---

# Part-of-Speech Tagging 1: Tags and the Most-Frequent-Tag Tagger

**"Book" is a thing in "read a book" and an action in "book a flight", and a computer has to find out which one it is looking at.**

## Before you start
<!-- bite: 0203ca3a-7f07-43be-9285-7a10decded17 -->

- You can cut a text into tokens: [[natural-language-processing/02-tokenisation|Tokenisation]].
- You know why the lemma of *saw* depends on its job: [[natural-language-processing/03-stop-words-stemming-and-lemmatisation|Stop Words, Stemming and Lemmatisation]].
- You know that a probability is a number from 0 to 1: [[mathematics/05-probability-statistics/03-probability/01-probability|Probability]].

**After this lesson you will be able to:**

1. Give each word of a sentence its part-of-speech tag.
2. Build a tagger that only counts, and find its accuracy.
3. Guess the tag of a word that nobody has seen before.

## What part-of-speech tagging is
<!-- bite: bab88c89-48b1-4d98-b804-6478d3e3788a -->

In primary school you learned that *rice* is a noun, *eat* is a verb and *hot* is an adjective. Those are **parts of speech**: the jobs that words do in a sentence.

> **Part-of-speech tagging is giving each token in a text a label, called a tag, that names its part of speech in that sentence.**

A **label** is a short name that you stick on something. The last three words, **in that sentence**, are the hard part. The tag belongs to the word *as it is used here*, not to the word in general.

It is often shortened to `POS tagging`. A program that does it is a **tagger**. Many later steps need it: finding lemmas, finding names, reading a sentence aloud, and working out who did what.

![The sentence Ada ate hot puffs, with a tag under each word: PROPN, VERB, ADJ, NOUN.](images/nlp-pos.svg)

## Think of it like this
<!-- bite: b890f726-75b4-4c2f-bc0c-b3aa320453d1 -->

Mr. Bello is a father at home, a driver at work and an usher in church. If someone asks "What is Mr. Bello?", you ask back: "Where is he now?" The place tells you the job.

Words are the same. *Water* is a thing in *drink water*, and an action in *water the plants*. Look at the neighbours, and you know the job.

Where it stops matching: Mr. Bello knows his own job, and you can ask him. A word can't tell you. You have to work it out from what stands around it.

![One man in three places with three jobs, and the word water in two sentences with two jobs.](images/nlp-bello.svg)

## The tags
<!-- bite: ddb29fe7-aba2-4a21-a642-2a3c20df7579 -->

A list of tags is a **tag set**. We use the Universal tag set, which was made to fit all languages. It has 17 tags. These 12 do nearly all the work:

| Tag | Name | Examples |
| :--- | :--- | :--- |
| NOUN | noun | rice, driver, idea |
| PROPN | proper noun, a name | Ada, Lagos |
| VERB | verb | eat, went |
| AUX | auxiliary, a helping verb | *is* going, *can* cook |
| ADJ | adjective | hot, big |
| ADV | adverb | quickly, very |
| PRON | pronoun | she, it |
| DET | determiner | the, a, this |
| ADP | adposition | in, on, from |
| NUM | number | two, 1,500 |
| CCONJ | joining word | and, but |
| PUNCT | punctuation | . , ? |

An **adposition** is what you know as a preposition. In some languages it stands after the noun, so it needed a wider name.

Older English corpora use the **Penn Treebank** tag set, which has 45 smaller tags. There, NN is one thing, NNS is several things, and VBD is a verb in the past.

![Twelve boxes with the tags, each with one example word.](images/nlp-tags.svg)

## Open and closed classes
<!-- bite: 7ac69f29-5015-42d8-8e51-6f1125143d7f -->

Which of these groups gets new words every year? Nouns, of course: *selfie*, *podcast*. Verbs too: *to google*. But when did you last hear a new word for *the*?

- An **open class** keeps taking in new words: nouns, names, verbs, adjectives and adverbs.
- A **closed class** has a small, fixed set of words: determiners, pronouns, adpositions, helping verbs and joining words.

This is good news for a tagger. It can learn all the words of a closed class by heart. And when it meets a word it has never seen, that word almost surely belongs to an open class.

![Two houses. The open one has a door with new words walking in, and the closed one has a locked door.](images/nlp-classes.svg)

## Worked example 1: tag a sentence by hand
<!-- bite: 88bedf1d-1dab-4acd-b89a-59c27f4f6b1c -->

Tag: *Ada quickly ate two hot puffs .*

Ask of each word: what is it doing **here**?

| Token | The question that helps | Tag |
| :--- | :--- | :--- |
| Ada | Is it the name of one person? | PROPN |
| quickly | Does it say **how** she ate? | ADV |
| ate | Is it what somebody did? | VERB |
| two | Does it say how many? | NUM |
| hot | Does it describe the puffs? | ADJ |
| puffs | Is it a thing? | NOUN |
| . | Is it a sign, not a word? | PUNCT |

Seven tokens, seven tags. Every token gets one, even the full stop.

![The seven tokens in a row, each with its tag below it in its own colour.](images/nlp-ex41.svg)

## Worked example 2: one word, two tags
<!-- bite: 63f8df8b-61e8-44a9-8d58-01f68281682f -->

Tag: *I can open the can .*

*Can* appears twice. Look at its neighbours each time:

1. *I **can** open*: it stands before a verb, and says that I am able to. That is a helping verb: **AUX**.
2. *the **can***: it comes after *the*. After a determiner you expect a thing: **NOUN**.

The answer is I/PRON can/AUX open/VERB the/DET can/NOUN ./PUNCT.

This is the usual way to write tags: the token, a slash, the tag.

> **A word is ambiguous when it can have more than one tag. Choosing the right one from the sentence is called disambiguation.**

**Ambiguous** means *with more than one possible meaning*. Most different words have only one tag. But the ambiguous ones, such as *that*, *back* and *can*, are used all the time, so about half of the tokens in an English text are ambiguous.

![The sentence I can open the can. The first can has the tag AUX and the second has NOUN, with arrows from their neighbours.](images/nlp-ex42.svg)

## The simplest tagger that learns
<!-- bite: 0e6c47d2-09bb-44e7-9cff-ee50e1eb5a45 -->

How would you build a tagger in one afternoon? Take a corpus that people have already tagged by hand. This is the **training data**. For each word, count how often it had each tag. Then always answer with the winner.

> **The most-frequent-tag tagger gives each word the tag that it had most often in the training data.**

In words: the chance that a word has a tag is the number of times it had that tag, divided by the number of times the word appeared. In symbols, with $C$ for **count**, $t$ for the tag and $w$ for the word:

$$P(t \mid w) = \dfrac{C(w, t)}{C(w)}$$

Read $P(t \mid w)$ as "the probability of the tag $t$, given the word $w$". The upright line means **given**: we already know the word.

![Tagged sentences go into a counting table, and the tallest bar of each word becomes its answer.](images/nlp-mft.svg)

## Worked example 3: which tag wins for "can"?
<!-- bite: e4f5b5fb-72ae-431f-91c7-16d305969f35 -->

In our training data, *can* appeared 40 times: 30 times as AUX and 10 times as NOUN. Find the probability of each tag. Which one will the tagger use?

**What we know:** $C(\text{can}, \text{AUX}) = 30$, $C(\text{can}, \text{NOUN}) = 10$, $C(\text{can}) = 40$. **What we want:** $P(\text{AUX} \mid \text{can}) = ?$ and $P(\text{NOUN} \mid \text{can}) = ?$

$$\begin{aligned}
P(\text{AUX} \mid \text{can}) &= \dfrac{C(\text{can}, \text{AUX})}{C(\text{can})} &&\text{put the values in} \\
P(\text{AUX} \mid \text{can}) &= \dfrac{30}{40} &&\text{divide} \\
P(\text{AUX} \mid \text{can}) &= \mathbf{0.75}
\end{aligned}$$

$$\begin{aligned}
P(\text{NOUN} \mid \text{can}) &= \dfrac{C(\text{can}, \text{NOUN})}{C(\text{can})} &&\text{put the values in} \\
P(\text{NOUN} \mid \text{can}) &= \dfrac{10}{40} &&\text{divide} \\
P(\text{NOUN} \mid \text{can}) &= \mathbf{0.25}
\end{aligned}$$

They add up to 1, as they must. **AUX** wins. So the tagger will say AUX for *every* "can", also for the one on the shelf. In the long run it will be wrong a quarter of the time on this word.

![Two bars for the word can: AUX at 0.75 and NOUN at 0.25. AUX has a crown.](images/nlp-ex43.svg)

## How good is a tagger?
<!-- bite: 83f8a444-a477-4241-9424-1b87a7e7446c -->

Let the tagger work on sentences that it didn't learn from, and compare its tags with the tags that a person gave. The person's tags are called the **gold** tags.

> **The accuracy of a tagger is the number of tokens it tagged correctly divided by the number of all the tokens.**

$$\text{accuracy} = \dfrac{\text{correct tokens}}{\text{all tokens}}$$

Why sentences that it didn't learn from? If your teacher gives you the exam questions a day before, your score says nothing about what you know.

![Two rows of tags, the tagger's and the gold ones. Green ticks where they agree and a red cross where they don't.](images/nlp-accuracy.svg)

## Worked example 4: tag a sentence and mark it
<!-- bite: 2d85be5d-6431-4871-8518-282a75e94076 -->

The training counts are:

| Word | Counts | Winner |
| :--- | :--- | :--- |
| the | DET 50 | DET |
| cook | VERB 12, NOUN 8 | VERB |
| can | AUX 30, NOUN 10 | AUX |
| wash | VERB 9, NOUN 1 | VERB |

Tag *the cook can wash the can*, and find the accuracy.

| | the | cook | can | wash | the | can |
| :--- | :-: | :-: | :-: | :-: | :-: | :-: |
| Tagger | DET | VERB | AUX | VERB | DET | AUX |
| Gold | DET | NOUN | AUX | VERB | DET | NOUN |
| Right? | yes | **no** | yes | yes | yes | **no** |

**What we know:** correct tokens $R = 4$, all tokens $N = 6$. **What we want:** $\text{accuracy} = ?$

$$\begin{aligned}
\text{accuracy} &= \dfrac{R}{N} &&\text{put the values in} \\
\text{accuracy} &= \dfrac{4}{6} &&\text{divide} \\
\text{accuracy} &= 0.667 &&\text{multiply by 100\% to get a percentage} \\
\text{accuracy} &= \mathbf{66.7\%}
\end{aligned}$$

Both mistakes come right after *the*. A person would never make them!

![The sentence with the tagger's tags. Cook and the second can are red, and both follow the word the.](images/nlp-ex44.svg)

## Worked example 5: what 97% really means
<!-- bite: db881d3b-4ca2-4423-ad3a-38dafc4f82f4 -->

On ordinary English news text, this simple tagger gets about 92% of the tokens right, and the best taggers get about 97%. That sounds nearly perfect. But a sentence is only useful if **all** its tags are right. What is the chance that a tagger with 97% makes no mistake in a sentence of 20 tokens?

Suppose that each token is a new chance, and one mistake doesn't bring another. Then multiply 0.97 by itself 20 times.

**What we know:** $a = 0.97$, $n = 20$. **What we want:** $P = ?$

$$\begin{aligned}
P &= a^n &&\text{put the values in} \\
P &= 0.97^{20} &&\text{work out the power} \\
P &= 0.544 &&\text{multiply by 100\% to get a percentage} \\
P &= \mathbf{54.4\%}
\end{aligned}$$

Only about half of the sentences are free of mistakes! With 92%, it is $0.92^{20}$, or 18.9%. So the small step from 92 to 97 is worth a lot of work.

![Two falling curves of the chance of a perfect sentence against its length. At 20 tokens they stand at 54.4 and 18.9 percent.](images/nlp-ex45.svg)

## Words nobody has tagged before
<!-- bite: 382cea0c-1354-4625-a565-e26bba2a6467 -->

*Zubi blorped slowly.* You have never seen *Zubi* or *blorped*. Yet you know that somebody named Zubi did something. How?

You looked at the **shape** of the words:

| Clue | Likely tag |
| :--- | :--- |
| capital letter in the middle of a sentence | PROPN |
| ends in *-ed* or *-ing* | VERB |
| ends in *-ly* | ADV |
| ends in *-ness* or *-tion* | NOUN |
| made of digits | NUM |
| no clue at all | NOUN |

Why NOUN when there is no clue? Because nouns are the biggest open class. These are good guesses, not laws: *red* ends in *-ed*, and it is no verb.

![The sentence Zubi blorped slowly, with the capital Z, the ending ed and the ending ly circled.](images/nlp-unknown.svg)

## The tagger in code
<!-- bite: 9f26c157-9f6f-4053-82b7-4b9d9a47bc6b -->

Save this as `tagger.py`, and run it with `python3 tagger.py`:

```python
from collections import Counter

counts = {
    "the": Counter(DET=50),
    "cook": Counter(VERB=12, NOUN=8),
    "can": Counter(AUX=30, NOUN=10),
    "wash": Counter(VERB=9, NOUN=1),
}

def guess(word):                      # for words we have never seen
    if word[0].isupper():
        return "PROPN"
    if word[0].isdigit():
        return "NUM"
    if word.endswith(("ed", "ing")):
        return "VERB"
    if word.endswith("ly"):
        return "ADV"
    return "NOUN"

def tag(word):
    if word in counts:
        return counts[word].most_common(1)[0][0]
    return guess(word)

words = "the cook can wash the can".split()
gold = "DET NOUN AUX VERB DET NOUN".split()
ours = [tag(w) for w in words]
right = sum(a == b for a, b in zip(ours, gold))

print(ours)
print(f"{right} of {len(gold)} right: {right / len(gold):.1%}")
print([tag(w) for w in "Zubi blorped slowly".split()])
```

It should print:

```text
['DET', 'VERB', 'AUX', 'VERB', 'DET', 'AUX']
4 of 6 right: 66.7%
['PROPN', 'VERB', 'ADV']
```

## Common pitfalls
<!-- bite: d562b870-352a-4875-bf64-dbe969acba73 -->

1. **Tagging the word and not its use.** Always read the whole sentence first.
2. **Leaving tokens out.** Punctuation gets a tag too.
3. **Mixing up AUX and VERB.** In *she is cooking*, *is* helps and *cooking* is the verb.
4. **Dividing by the wrong count.** For $P(t \mid w)$, divide by how often the **word** appeared, not by how often the tag did.
5. **Testing on the training data.** The accuracy then looks better than it is.
6. **Being happy with 92%.** That is what you get for only counting. A clever tagger has to beat it.

## Check your understanding
<!-- bite: 04dce08f-7120-45be-81a1-e06dc854b175 -->

1. <!-- q: mcq id="7f7e4baf" -->
   What is the tag of *water* in *Please water the flowers*?

   - [ ] NOUN
   - [x] VERB
   - [ ] ADJ

   <details><summary>Answer</summary>

   Here *water* is something you do. In *a cup of water* it would be a NOUN.

   </details>

2. <!-- q: mcq id="2918de93" -->
   Which of these are closed classes?

   - [x] DET (the, a, this)
   - [ ] NOUN (rice, driver)
   - [x] PRON (she, it)
   - [ ] VERB (eat, went)

   <details><summary>Answer</summary>

   Determiners and pronouns have a small, fixed set of words. New nouns and verbs appear every year.

   </details>

3. <!-- q: gap id="a896739a" answers="gold" -->
   The tags that a person gave, and that we compare a tagger with, are called the ___ tags.

   <details><summary>Answer</summary>

   Gold.

   </details>

4. <!-- q: exact id="0cc0d65f" answer="ADV" accept="adverb" -->
   You have never seen the word *flimply*, in *he flimply opened the gate*. Which Universal tag would you guess?

   <details><summary>Answer</summary>

   It ends in *-ly*, and it says how he opened the gate. So it is most likely an adverb, **ADV**.

   </details>

5. <!-- q: open id="5471fc8c" -->
   Why does the most-frequent-tag tagger make the same mistake again and again on a word such as *cook*?

   <details><summary>Answer</summary>

   It looks only at the word, never at the neighbours. So it gives *cook* the same tag in every sentence, the one that was most frequent in the training data. In every sentence where *cook* has its other job, it is wrong.

   </details>

## Check your understanding: worked problems
<!-- bite: 087ba02a-6b74-4048-aec1-1170e355445c -->

1. <!-- q: exact id="946507c0" answer="0.7" accept="7/10|70%" -->
   In a tagged corpus, *book* appears 50 times: 35 times as NOUN and 15 times as VERB. What is $P(\text{NOUN} \mid \text{book})$?

   <details><summary>Answer</summary>

   **What we know:** $C(\text{book}, \text{NOUN}) = 35$, $C(\text{book}) = 50$. **What we want:** $P(\text{NOUN} \mid \text{book}) = ?$

   $$\begin{aligned}
   P(\text{NOUN} \mid \text{book}) &= \dfrac{C(\text{book}, \text{NOUN})}{C(\text{book})} &&\text{put the values in} \\
   P(\text{NOUN} \mid \text{book}) &= \dfrac{35}{50} &&\text{divide} \\
   P(\text{NOUN} \mid \text{book}) &= \mathbf{0.7}
   \end{aligned}$$

   </details>

2. <!-- q: exact id="2ba7f833" answer="80" accept="80%|0.8" -->
   A tagger says *the/DET fish/NOUN swim/NOUN very/ADV fast/ADV*. The gold tags are DET NOUN VERB ADV ADV. What is its accuracy, in percent?

   <details><summary>Answer</summary>

   Only *swim* is wrong.

   **What we know:** $R = 4$, $N = 5$. **What we want:** $\text{accuracy} = ?$

   $$\begin{aligned}
   \text{accuracy} &= \dfrac{R}{N} &&\text{put the values in} \\
   \text{accuracy} &= \dfrac{4}{5} &&\text{divide} \\
   \text{accuracy} &= 0.8 &&\text{multiply by 100\% to get a percentage} \\
   \text{accuracy} &= \mathbf{80\%}
   \end{aligned}$$

   </details>

3. <!-- q: exact id="6a55a5a5" answer="0.59049" sigfigs="2" -->
   A tagger is right on 90% of the tokens, and its mistakes don't depend on each other. What is the chance that all 5 tokens of a short sentence are right? Give it as a number from 0 to 1.

   <details><summary>Answer</summary>

   **What we know:** $a = 0.9$, $n = 5$. **What we want:** $P = ?$

   $$\begin{aligned}
   P &= a^n &&\text{put the values in} \\
   P &= 0.9^5 &&\text{work out the power} \\
   P &= \mathbf{0.590}
   \end{aligned}$$

   </details>

4. <!-- q: exact id="fa92db48" answer="460" -->
   A tagger has an accuracy of 92%. How many tokens does it get right in a text of 500 tokens?

   <details><summary>Answer</summary>

   **What we know:** $\text{accuracy} = 0.92$, $N = 500$. **What we want:** $R = ?$

   $$\begin{aligned}
   \text{accuracy} &= \dfrac{R}{N} &&\text{put the values in} \\
   0.92 &= \dfrac{R}{500} &&\text{multiply both sides by 500} \\
   \mathbf{460} &= R
   \end{aligned}$$

   </details>

## Flashcards
<!-- bite: a802ee95-731a-4d76-b1cc-e65bcc417343 -->

1. <!-- card: id="8f833105" --> What is part-of-speech tagging?

   <details><summary>Answer</summary>

   Giving each token in a text a tag that names its part of speech in that sentence.

   </details>

2. <!-- card: id="dae374d3" --> What is the difference between an open and a closed class?

   <details><summary>Answer</summary>

   An open class keeps taking in new words (nouns, verbs). A closed class has a small, fixed set (determiners, pronouns).

   </details>

3. <!-- card: id="efae1603" --> What does the most-frequent-tag tagger do?

   <details><summary>Answer</summary>

   It gives each word the tag that it had most often in the training data.

   </details>

4. <!-- card: id="57562c3b" --> State the formula for $P(t \mid w)$.

   <details><summary>Answer</summary>

   $P(t \mid w) = \dfrac{C(w, t)}{C(w)}$: how often the word had the tag, divided by how often the word appeared.

   </details>

5. <!-- card: id="f82ec19f" --> What is the accuracy of a tagger?

   <details><summary>Answer</summary>

   The tokens it tagged correctly, divided by all the tokens.

   </details>

## Practice — independent task
<!-- bite: 613f9abd-6a97-431d-a820-46691276073c -->

1. Write three sentences in which *cook*, *water* or *can* appears with two different jobs.
2. Tag every token by hand with the Universal tags. These are your gold tags.
3. Add your words to the counts in `tagger.py`, with counts that you make up, and let it tag your sentences.
4. Find its accuracy.

**Done when:** you have an accuracy, and for each mistake you can point at the neighbour that would have given the right answer.

## Before moving on
<!-- bite: ddaa720a-d5de-4717-87e0-afeb7d40b7c8 -->

You are done when you can, with the lesson closed:

- [ ] Tag a short sentence with the Universal tags.
- [ ] Find $P(t \mid w)$ from counts, and an accuracy from two rows of tags.
- [ ] Say why the simplest tagger can't tell the two jobs of *can* apart.

Both mistakes in example 4 stood right after *the*, and the tagger never looked back. What if it could use the tag before? **Next:** [[natural-language-processing/05-part-of-speech-tagging-2|Part-of-Speech Tagging 2]].

## Related
<!-- bite: bca64fd4-04c0-443a-b1f5-3b868af710f8 -->

- [[natural-language-processing/03-stop-words-stemming-and-lemmatisation|Stop Words, Stemming and Lemmatisation]]: where a word's job decides its lemma
- [[machine-learning/06-classical-ml/17-naive-bayes-1|Naive Bayes 1]]: another method that only counts

## About this lesson
<!-- bite: 73bc3a60-59d9-43b6-827a-5c1c5e59e24d -->

- **Not run yet:** `tagger.py` hasn't been run, so its output here is what it should print, not what it printed. Listed in labs/README.md, "Labs not run yet".
- **Level:** Beginner in natural language processing. **Covers:** parts of speech, the Universal and Penn Treebank tag sets, open and closed classes, ambiguity, the most-frequent-tag tagger, accuracy, and unknown words. Part 1 of 2 on part-of-speech tagging. For "Part-of-speech tagging" in LAG-SSG 563. The accuracies of 92% and 97%, and the share of ambiguous tokens, are the usual figures for English news text in Jurafsky and Martin, *Speech and Language Processing*. Every worked number is checked, and every picture drawn, by `scripts/diagrams/nlp_lessons.py`.
