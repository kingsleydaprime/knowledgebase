---
id: 305b9bd8-d4c1-43e8-bcaa-80675349dfa5
---

# Stop Words, Stemming and Lemmatisation

**A person who searches for "cooking" also wants the page that says "cooked", and a computer must be taught that the two belong together.**

## Before you start
<!-- bite: f710972a-a4df-4fcc-8ccd-182f73699e19 -->

- You can cut a text into tokens, and you know what a type is: [[natural-language-processing/02-tokenisation|Tokenisation]].
- You can find a percentage.

**After this lesson you will be able to:**

1. Take stop words out of a text, and say when you must not.
2. Stem a word by hand with the first rules of the Porter stemmer.
3. Find a word's lemma, and choose between stemming and lemmatisation.

## What normalising words is
<!-- bite: 141268cb-5db5-4ffd-a13a-8370a2ab98cd -->

Tokenisation gave us tokens. But *cook*, *cooks*, *cooked* and *cooking* came out as four different types, as if they had nothing to do with each other. And tokens such as *the* and *is* fill the text without telling us what it is about.

> **Text normalisation is turning the different forms of a word into one standard form, so that a computer treats them as the same word.**

A **form** is one way in which a word can appear. **Standard** means that everybody agreed to use it.

You already know one kind: lowercasing. Here are two stronger ones, **stemming** and **lemmatisation**. We begin with something simpler, throwing the empty words away.

![Four forms of cook on the left, all pointing to one box, cook, on the right.](images/nlp-norm.svg)

## Think of it like this
<!-- bite: f21ddced-2f2e-4e28-b94d-3bb9abdf2461 -->

In one compound they call the same boy *Chinedu*, *Nedu* and *Edu*. If you want to count how many times people called him today, you first write one name for all three. Otherwise you report three boys!

Normalising words does the same: one name for all the forms.

Where it stops matching: a mother knows which boy each name belongs to. A rule doesn't know anything. It can join two words that are strangers, such as *universe* and *university*, only because they look alike.

![Three names, Chinedu, Nedu and Edu, pointing to one boy.](images/nlp-names.svg)

## Stop words
<!-- bite: 1412c031-8be6-4d70-97f6-5916372c2513 -->

Read this message with some words covered: *rice … bukka … good*. You can still guess what it is about! The covered words were *the*, *at* and *is*.

> **Stop words are very common words, such as "the", "is" and "at", that are removed from a text because they say little about its subject.**

The words are on a list, called the **stop list**. Someone wrote it, or you take the most frequent words of your corpus. The job is then easy: go through the tokens, and drop each one that is on the list.

What do you gain? The text gets shorter, the work gets faster, and the words that carry the subject stand out.

![A sentence with the words the, at and is in grey, and rice, bukka and good standing out.](images/nlp-stop.svg)

## Worked example 1: remove the stop words
<!-- bite: 6a921570-846b-4c27-b0cd-a5e850d94689 -->

The stop list is: *the, at, is, not, and*. The text, already cut and lowercased, is: *the rice at the bukka is not bad and the stew is good*. What is left, and by what percentage did the text shrink?

Drop *the* three times, *at*, *is* two times, *not* and *and*: 8 tokens. What stays is *rice bukka bad stew good*.

**What we know:** tokens before $N = 13$, tokens removed $R = 8$. **What we want:** $\text{shrink} = ?$

$$\begin{aligned}
\text{shrink} &= \dfrac{R}{N} &&\text{put the values in} \\
\text{shrink} &= \dfrac{8}{13} &&\text{divide} \\
\text{shrink} &= 0.615 &&\text{multiply by 100\% to get a percentage} \\
\text{shrink} &= \mathbf{61.5\%}
\end{aligned}$$

More than half of the text was stop words. But read what is left again. *Rice bukka bad*? The customer said **not** bad!

![Thirteen tokens. Eight are crossed out, and rice, bukka, bad, stew and good are left.](images/nlp-ex31.svg)

## When you must keep them
<!-- bite: 584f54f6-37e5-4bcb-aef1-a45128d5a21e -->

Dropping *not* turned praise into a complaint. So look at the job first:

| The job | Remove stop words? | Why |
| :--- | :--- | :--- |
| find the subject of a text | yes | *the* has no subject |
| simple search | often | shorter lists to look through |
| like or dislike? | keep *not*, *no*, *but* | they turn the meaning round |
| translate, answer, chat | no | the sentence needs every word |

*To be or not to be* is a famous line. Many stop lists would delete all of it!

Large language models keep every word.

![The words not bad. With the stop list, only bad is left, and the smiling face becomes a sad one.](images/nlp-notbad.svg)

## Parts of a word
<!-- bite: 717fd9a0-7123-4dce-a625-ceacc9a48987 -->

To join *cook* and *cooked* we must look inside words. You need four names:

1. **Stem**: This is the main part of the word, which is left when the endings are cut off. In *cooked*, the stem is *cook*.
2. **Affix**: This is a piece that is added to a stem. In front it is a **prefix** (*un* in *unfair*), and at the end it is a **suffix** (*ed* in *cooked*).
3. **Inflection**: This is a change in a word's form to fit the grammar, with the same basic meaning. *Plate* becomes *plates*, and *cook* becomes *cooked*.
4. **Lemma**: This is the form that you look up in a dictionary. For *went*, it is *go*.

![The word uncooked in three parts: the prefix un, the stem cook and the suffix ed.](images/nlp-parts.svg)

## Stemming
<!-- bite: cd0f8d55-e5c3-478b-be02-e1e4dc88cb30 -->

> **Stemming is cutting the endings off a word with fixed rules, so that only its stem is left. The stem doesn't have to be a real word.**

A **fixed rule** is a rule that is the same for every word, such as: "if it ends in *ies*, write *i*".

The best-known set of rules for English was written by Martin Porter in 1980. It works in five steps. We use the first one, which handles plurals, *-ed* and *-ing*. The other four cut longer endings, such as *-ness* and *-ation*, in the same way.

*Berries* becomes *berri*, and *berry* becomes *berri* too. No dictionary has *berri*, and it doesn't matter! Both forms landed on the same label, and that is all we wanted.

![Berry and berries both go through a rule and land on berri.](images/nlp-stemming.svg)

## Step 1a: plurals
<!-- bite: 43fe7de6-659a-4e27-9500-c890061386d3 -->

Look at the end of the word. Take the **first** row that fits, and use only that one:

| Ends in | Write | Example |
| :--- | :--- | :--- |
| *sses* | *ss* | dresses → dress |
| *ies* | *i* | berries → berri |
| *ss* | *ss* | class → class |
| *s* | nothing | plates → plate |

Why is there a rule that changes nothing, *ss* → *ss*? It protects the word. Without it, *class* would fall to the last row and become *clas*.

![Four words go down a ladder of four rules, and each one stops at the first rule that fits.](images/nlp-step1a.svg)

## Counting the size of a stem
<!-- bite: 7d258331-87ab-4f9c-9c83-60aa9d8e7777 -->

*Baking* must become *bake*, but *sing* must not become *s*. So the rules have to know how much word is left. Porter counts it like this.

1. Write **V** for a vowel and **C** for a consonant. The vowels are *a, e, i, o, u*, and also a *y* that comes after a consonant, as in *fry*.
2. Squeeze every run of the same letter: `CC` becomes `C`, and `VV` becomes `V`.
3. Count how many times `VC` stands there.

> **The measure of a stem, m, is the number of times that a vowel group is followed by a consonant group in it.**

It is close to the number of syllables, the beats you clap when you say a word.

![The word plate as C C V C V, then squeezed to C V C V, with one vowel-consonant pair marked. So m is 1.](images/nlp-measure.svg)

## Worked example 2: find three measures
<!-- bite: a6b8c1d3-a6b9-44bf-acb2-27a62be078ff -->

Find $m$ for *fry*, *plate* and *tomatoes*.

| Word | Letters | Squeezed | `VC` pairs | $m$ |
| :--- | :--- | :--- | :--- | :-: |
| *fry* | C C V | C V | none | **0** |
| *plate* | C C V C V | C V C V | *at* | **1** |
| *tomatoes* | C V C V C V V C | C V C V C V C | *om*, *at*, *oes* | **3** |

In *fry*, the *y* comes after the consonant *r*, so it is a vowel. In *tomatoes*, *o* and *e* stand together, so they are one vowel group.

**Your turn.** Find $m$ for *kitchen*.

<details><summary>Check</summary>

k-i-tch-e-n is C V C V C. The `VC` pairs are *itch* and *en*, so $m = 2$.

</details>

![The three words with their vowel groups in orange and consonant groups in blue, and a bracket under every vowel-consonant pair.](images/nlp-ex32.svg)

## Step 1b: words in -ed and -ing
<!-- bite: 15d78575-9638-4013-b060-91e85e9d6034 -->

Again, take the first row that fits:

| Ends in | Condition on what is left | Write |
| :--- | :--- | :--- |
| *eed* | its $m$ is more than 0 | *ee* |
| *ed* | it has a vowel | nothing |
| *ing* | it has a vowel | nothing |

If *ed* or *ing* was cut off, the word may need a repair:

1. It now ends in *at*, *bl* or *iz*: add *e*. (*creat* → *create*)
2. It ends in a double consonant, but not *ll*, *ss* or *zz*: drop one. (*plann* → *plan*)
3. Its $m$ is 1, and it ends in consonant, vowel, consonant, where the last one isn't *w*, *x* or *y*: add *e*. (*bak* → *bake*)

Step 1c is short: if the word ends in *y* and there is a vowel before it, write *i*. (*berry* → *berri*)

![A road map: cut ed or ing if a vowel is left, then repair the end if needed.](images/nlp-step1b.svg)

## Worked example 3: four words in -ing
<!-- bite: 26a74f49-2ebb-4af3-b35b-2a37d6476ade -->

Stem *cooking*, *planning*, *baking* and *sing* with step 1b.

| Word | What is left without *ing* | Has a vowel? | Repair | Stem |
| :--- | :--- | :-: | :--- | :--- |
| *cooking* | cook | yes | none | **cook** |
| *planning* | plann | yes | double *n*: drop one | **plan** |
| *baking* | bak | yes | $m = 1$, ends C V C: add *e* | **bake** |
| *sing* | s | **no** | nothing was cut | **sing** |

Why doesn't *cook* get an *e* too? Its $m$ is 1, but it ends in V V C, not C V C. And *sing* stays whole, because *s* alone has no vowel. That one condition saves *sing*, *king*, *ring* and *bring*.

![Four words go through the knife. Cook, plan and bake come out, and sing goes round it.](images/nlp-ex33.svg)

## Where stemming goes wrong
<!-- bite: 5a6eb387-4a90-4082-b874-b9b27306c468 -->

A rule has no idea what a word means. So it can fail in two ways:

- **Over-stemming** cuts too much, and strangers become one word. The full Porter stemmer turns both *universe* and *university* into *univers*.
- **Under-stemming** cuts too little, and one family stays apart. *Go* and *went* never meet, because no ending can turn one into the other.

The first mistake brings you pages you didn't ask for. The second hides pages you wanted.

![Left: universe and university are joined by mistake. Right: go and went stay apart by mistake.](images/nlp-overunder.svg)

## Lemmatisation
<!-- bite: 5749a21a-1f86-45c3-aae6-9b91cdcc394d -->

For *went* you don't need a knife. You need a dictionary.

> **Lemmatisation is replacing a word with its lemma, the form found in a dictionary, by using a vocabulary and the word's job in the sentence.**

The word's **job** is its part of speech: is it a noun here, a verb, or something else? The job matters, because the same letters can have two lemmas:

- *I **saw** him.* Here it is a verb, and the lemma is *see*.
- *Bring the **saw**.* Here it is a noun, a tool, and the lemma is *saw*.

A stemmer would say *saw* both times.

![The word saw splits into two paths. As a verb its lemma is see, and as a noun it is saw.](images/nlp-saw.svg)

## Worked example 4: stem against lemma
<!-- bite: 63ff9ca3-46be-48bf-8b28-866fc5edddc3 -->

Take the sentence *The mice were running and she saw the leaves*, about a woman looking up at a tree. For the five bold words in the table, find the step 1 stem and the lemma. How often do the two agree?

| Word | Job | Stem | Lemma | Same? |
| :--- | :--- | :--- | :--- | :-: |
| **mice** | noun | mice | mouse | no |
| **were** | verb | were | be | no |
| **running** | verb | run | run | **yes** |
| **saw** | verb | saw | see | no |
| **leaves** | noun | leave | leaf | no |

**What we know:** agreements $S = 1$, words $N = 5$. **What we want:** $\text{agree} = ?$

$$\begin{aligned}
\text{agree} &= \dfrac{S}{N} &&\text{put the values in} \\
\text{agree} &= \dfrac{1}{5} &&\text{divide} \\
\text{agree} &= 0.2 &&\text{multiply by 100\% to get a percentage} \\
\text{agree} &= \mathbf{20\%}
\end{aligned}$$

We chose hard words on purpose. On ordinary words such as *plates* and *cooked*, the two agree much more often.

![Five words with their stem above and their lemma below. Only running gives the same answer in both.](images/nlp-ex34.svg)

## Which one should you use?
<!-- bite: e4e2e5bf-7688-4f78-b606-499e1bed6052 -->

| | Stemming | Lemmatisation |
| :--- | :--- | :--- |
| works with | rules | a dictionary and the word's job |
| speed | very fast | slower |
| result | maybe not a word (*berri*) | always a word (*berry*) |
| good for | search over millions of pages | text that people read, careful analysis |

And a large language model? It uses neither. It has seen so much text that it learned by itself that *cook* and *cooked* are family. But for a small, quick system on a cheap computer, a few rules still do good work.

![A scale: speed on the side of stemming, correct words on the side of lemmatisation.](images/nlp-choose.svg)

## Step 1 in code
<!-- bite: b1d9df9c-1ee2-46d0-8992-3b897d41e8ec -->

Save this as `stem.py`, and run it with `python3 stem.py`:

```python
import re

def shape(w):
    """'plate' -> 'CCVCV'"""
    s = ""
    for i, c in enumerate(w):
        vowel = c in "aeiou" or (c == "y" and s[-1:] == "C")
        s += "V" if vowel else "C"
    return s

def m(w):
    return len(re.findall("V+C+", shape(w)))

def repair(w):
    if w.endswith(("at", "bl", "iz")):
        return w + "e"
    if w[-1:] == w[-2:-1] and shape(w)[-1] == "C" and w[-1] not in "lsz":
        return w[:-1]
    if m(w) == 1 and shape(w).endswith("CVC") and w[-1] not in "wxy":
        return w + "e"
    return w

def stem(w):
    for end, new in (("sses", "ss"), ("ies", "i"), ("ss", "ss"), ("s", "")):
        if w.endswith(end):                          # step 1a
            w = w[:-len(end)] + new
            break
    if w.endswith("eed"):                            # step 1b
        w = w[:-1] if m(w[:-3]) > 0 else w
    else:
        for end in ("ed", "ing"):
            if w.endswith(end) and "V" in shape(w[:-len(end)]):
                w = repair(w[:-len(end)])
                break
    if w.endswith("y") and "V" in shape(w[:-1]):     # step 1c
        w = w[:-1] + "i"
    return w

for word in "dresses berries class plates cooking planning baking sing agreed berry fry".split():
    print(word, "->", stem(word))
```

It should print:

```text
dresses -> dress
berries -> berri
class -> class
plates -> plate
cooking -> cook
planning -> plan
baking -> bake
sing -> sing
agreed -> agree
berry -> berri
fry -> fry
```

## Common pitfalls
<!-- bite: 91e9a8aa-1f98-42b1-aa94-9cabe8d41542 -->

1. **Using a stop list without reading it.** Look for *not*, *no* and *never* first.
2. **Expecting a stem to be a real word.** *Berri* is fine. A lemma must be real.
3. **Using two rows of step 1a.** The first row that fits is the only one.
4. **Counting a *y* wrongly.** After a consonant it is a vowel (*fry*). At the start of a word, or after a vowel, it is a consonant (*yam*, *toy*).
5. **Using English rules for another language.** Each language needs its own.
6. **Lemmatising without the word's job.** *Saw* has two lemmas.

## Check your understanding
<!-- bite: 1bcc4925-9eac-445b-90a3-2a07c20d978d -->

1. <!-- q: mcq id="e5e5541a" -->
   For which job is it dangerous to remove the word *not*?

   - [ ] Finding the subject of a news page
   - [x] Deciding whether a customer liked the food
   - [ ] Counting how often *rice* appears

   <details><summary>Answer</summary>

   *Not good* would become *good*. The other two jobs don't depend on the word *not*.

   </details>

2. <!-- q: mcq id="46e68d46" -->
   Which method can turn *better* into *good*?

   - [ ] Stemming
   - [x] Lemmatisation
   - [ ] Removing stop words

   <details><summary>Answer</summary>

   No rule about endings can turn *better* into *good*. A dictionary can.

   </details>

3. <!-- q: gap id="7eb77e53" answers="suffix;prefix" -->
   In *unhappily*, *ly* is a ___ and *un* is a ___.

   <details><summary>Answer</summary>

   Suffix, prefix. A suffix stands at the end, and a prefix in front.

   </details>

4. <!-- q: open id="78192719" -->
   What is the difference between over-stemming and under-stemming? Give an example of each.

   <details><summary>Answer</summary>

   Over-stemming cuts too much, so that words with different meanings get the same stem, such as *universe* and *university*. Under-stemming cuts too little, so that forms of one word get different stems, such as *go* and *went*.

   </details>

## Check your understanding: worked problems
<!-- bite: ae399de6-edd9-4a9f-a2b2-d2e1d285e4ad -->

1. <!-- q: exact id="64ca5506" answer="50" accept="50%|0.5" -->
   The stop list is *the, a, is, in*. By what percentage does this text shrink when the stop words are removed? *the goat is in the yard eating a green leaf*

   <details><summary>Answer</summary>

   Removed: *the* two times, *is*, *in* and *a*.

   **What we know:** $N = 10$, $R = 5$. **What we want:** $\text{shrink} = ?$

   $$\begin{aligned}
   \text{shrink} &= \dfrac{R}{N} &&\text{put the values in} \\
   \text{shrink} &= \dfrac{5}{10} &&\text{divide} \\
   \text{shrink} &= 0.5 &&\text{multiply by 100\% to get a percentage} \\
   \text{shrink} &= \mathbf{50\%}
   \end{aligned}$$

   </details>

2. <!-- q: exact id="34f71764" answer="2" -->
   What is the measure $m$ of *market*?

   <details><summary>Answer</summary>

   m-a-rk-e-t is C V C V C. The `VC` pairs are *ark* and *et*, so $m = 2$.

   </details>

3. <!-- q: exact id="dd07c611" answer="hope" -->
   Stem *hoping* with step 1b.

   <details><summary>Answer</summary>

   1. Without *ing*, *hop* is left. It has a vowel, so the cut is allowed.
   2. *Hop* has $m = 1$ and ends in C V C, and *p* isn't *w*, *x* or *y*. So add *e*.

   The stem is **hope**.

   </details>

4. <!-- q: exact id="e7635998" answer="stop" -->
   Stem *stopped* with step 1b.

   <details><summary>Answer</summary>

   1. Without *ed*, *stopp* is left. It has a vowel, so the cut is allowed.
   2. It ends in a double consonant that isn't *ll*, *ss* or *zz*. So drop one *p*.

   The stem is **stop**.

   </details>

5. <!-- q: exact id="424bb1b5" answer="62.5" accept="62.5%|0.625" -->
   A vocabulary of 8 types becomes 3 types after stemming. By what percentage did it shrink?

   <details><summary>Answer</summary>

   **What we know:** types before $N = 8$, and $8 - 3 = 5$ types are gone, so $R = 5$. **What we want:** $\text{shrink} = ?$

   $$\begin{aligned}
   \text{shrink} &= \dfrac{R}{N} &&\text{put the values in} \\
   \text{shrink} &= \dfrac{5}{8} &&\text{divide} \\
   \text{shrink} &= 0.625 &&\text{multiply by 100\% to get a percentage} \\
   \text{shrink} &= \mathbf{62.5\%}
   \end{aligned}$$

   </details>

## Flashcards
<!-- bite: 27ff81e5-b6a5-448d-a46d-c0d1f92df69b -->

1. <!-- card: id="77005e54" --> What are stop words?

   <details><summary>Answer</summary>

   Very common words, such as *the* and *is*, that are removed because they say little about the subject of a text.

   </details>

2. <!-- card: id="f5c43cc7" --> What is stemming?

   <details><summary>Answer</summary>

   Cutting the endings off a word with fixed rules, so that only its stem is left. The stem doesn't have to be a real word.

   </details>

3. <!-- card: id="db4835e8" --> What is lemmatisation?

   <details><summary>Answer</summary>

   Replacing a word with its dictionary form, by using a vocabulary and the word's part of speech.

   </details>

4. <!-- card: id="f455891d" --> What does the measure $m$ of a stem count?

   <details><summary>Answer</summary>

   How many times a vowel group is followed by a consonant group.

   </details>

5. <!-- card: id="8cafc114" --> Why does the Porter stemmer leave *sing* alone?

   <details><summary>Answer</summary>

   Without *ing*, only *s* is left, and it has no vowel.

   </details>

## Practice — independent task
<!-- bite: c844e166-7783-4822-b042-3e02b9a7da1f -->

1. Take ten English words from a page in front of you. At least four should end in *-s*, *-ed* or *-ing*.
2. Stem each one by hand with steps 1a, 1b and 1c, and write its lemma beside it.
3. Give the same ten words to `stem.py`.
4. Mark each word: did your hand and the program agree? Did the stem and the lemma agree?

**Done when:** every difference between your hand and the program is explained, and you have found one word where stemming goes wrong.

## Before moving on
<!-- bite: f90ac6d2-ba77-408a-a8a6-7c0d191d3c77 -->

You are done when you can, with the lesson closed:

- [ ] Say what stop words are, and when to keep them.
- [ ] Find the measure of a stem, and stem a word in *-s*, *-ed* or *-ing*.
- [ ] Say how a stem differs from a lemma.

To find the lemma of *saw*, we had to know whether it was a noun or a verb. We just looked and knew. How can a computer know? **Next:** [[natural-language-processing/04-part-of-speech-tagging-1|Part-of-Speech Tagging 1]].

## Related
<!-- bite: 53f32ef5-8469-41c5-b3ca-b707739569db -->

- [[natural-language-processing/02-tokenisation|Tokenisation]]: where the tokens come from
- [[machine-learning/06-classical-ml/18-naive-bayes-2|Naive Bayes 2]]: counting the words that are left

## About this lesson
<!-- bite: a8386c84-a250-497f-9364-e34581398707 -->

- **Not run yet:** `stem.py` hasn't been run, so its output here is what it should print, not what it printed. Listed in labs/README.md, "Labs not run yet".
- **Level:** Beginner in natural language processing. **Covers:** stop words, stems, affixes and lemmas, step 1 of the Porter stemmer with the measure, over- and under-stemming, and lemmatisation. For "Text preprocessing: stop words, stemming and lemmatisation" in LAG-SSG 563. The rules are from M. F. Porter, "An algorithm for suffix stripping" (1980). Every worked number is checked, and every picture drawn, by `scripts/diagrams/nlp_lessons.py`.
