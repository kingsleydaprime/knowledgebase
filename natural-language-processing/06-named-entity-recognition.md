---
id: cad3d8d9-2fd1-4850-a3ca-24da36f75b43
---

# Named Entity Recognition

**A computer can read a newspaper page and mark every person, place and organisation on it, even names it has never met before.**

## Before you start
<!-- bite: 3c7cf9d8-7560-436b-a750-c07fb67eb2ce -->

- You can give every word a tag: [[natural-language-processing/04-part-of-speech-tagging-1|Part-of-Speech Tagging 1]].
- You know that the tag before a word is a clue: [[natural-language-processing/05-part-of-speech-tagging-2|Part-of-Speech Tagging 2]].

**After this lesson you will be able to:**

1. Mark names in a sentence with BIO tags, and read them back.
2. Find names with a list, and choose the type of a name from its clues.
3. Score a name finder with precision, recall and F1.

## What named entity recognition is
<!-- bite: 80b82ac4-412d-4498-85a2-f352a2fd7f1d -->

The tagger of the last lesson can say that *Dangote* is a proper noun. It can't say if that is the man or his company. And in *Port Harcourt* it sees two proper nouns, not one city.

> **A named entity is a real thing that has its own name, such as a person, a place or an organisation.**

> **Named entity recognition (NER) is the task of finding every named entity in a text and labelling it with its type.**

Big grammar, abi? Take it one word at a time. An **entity** is just a *thing*. **Named** means that it has its own name: *Kano* is a named entity, but *city* is not. **Recognition** means spotting something and knowing what it is.

![A sentence in which Ada Obi, First Bank and Port Harcourt are marked in three colours.](images/nlp-ner.svg)

## Think of it like this
<!-- bite: c56eabbb-a4db-4bc9-b11a-816087bd3044 -->

You have a newspaper page and three highlighters. Blue is for people, green is for places, and orange is for organisations. Your job is to go through the page and colour every name.

You have to decide two things each time:

- **Where does the name start and stop?** If you colour only *Port* and leave out *Harcourt*, you have marked half a city.
- **Which colour is it?** *Chelsea* can be a girl, a part of London or a football club.

Where it stops matching: you know many of these names already. The computer has only the words on the page, and what it has counted before.

![Three highlighters, for people, places and organisations, beside a page with coloured lines.](images/nlp-highlighters.svg)

## The types
<!-- bite: 8f68ad33-fc5a-4e98-af14-f6ab2bebb976 -->

Most systems use a small set of types, with short labels:

| Label | Type | Examples |
| :--- | :--- | :--- |
| PER | person | Ada Obi, Wole Soyinka |
| LOC | location, a place | Kano, River Niger |
| ORG | organisation: a company, school, club or ministry | First Bank, UNILAG |

Many systems also mark dates and amounts of money, because people often search for them.

What is it good for? A news site uses it to list every story about Kano. A bank uses it to find the names in a complaint. And before you publish a letter, it can hide the names of private people.

The words that make up one name are called a **span**. A span is a stretch of words that stand side by side. *Port Harcourt* is a span of two tokens.

![Three cards, PER, LOC and ORG, each with a small drawing and an example.](images/nlp-types.svg)

## BIO tags: names as word tags
<!-- bite: b1fdf106-9552-4156-8a92-3afe65b57ed3 -->

We already have taggers that give each word one tag. Can we use them for names that are two or three words long? Yes, with three letters:

- **B** is for *beginning*: the first word of a name.
- **I** is for *inside*: any later word of the same name.
- **O** is for *outside*: this word is not in a name.

B and I also carry the type. So *Port* gets **B-LOC** and *Harcourt* gets **I-LOC**.

> **BIO tagging gives every token one tag that says if it begins a named entity, is inside one, or is outside all of them.**

One rule follows from this: an I never comes straight after an O. A name can't have an inside before it has a beginning!

To read the names back, start at each B and collect every I that comes after it.

![The span Port Harcourt with B-LOC on its first word and I-LOC on its second, and O on the words around it.](images/nlp-bio.svg)

## Worked example 1: tag a sentence
<!-- bite: 2f345986-d195-4e62-a474-250b3a5244b5 -->

Give BIO tags to *Ada Obi sells fish in Port Harcourt.*

**Step 1: find the spans.** *Ada Obi* is a person. *Port Harcourt* is a place. *Fish* is a thing, but it isn't a name.

**Step 2: tag every token.** The first word of each span gets B, the next gets I, and all the others get O.

| Token | Ada | Obi | sells | fish | in | Port | Harcourt | . |
| :--- | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: |
| Tag | **B-PER** | **I-PER** | O | O | O | **B-LOC** | **I-LOC** | O |

Eight tokens, eight tags, two names. The full stop is a token too, so it also needs its O.

**Your turn.** Tag *UNILAG is in Lagos.*

<details><summary>Check</summary>

B-ORG, O, O, B-LOC, O. Each name has one word, so there is no I at all.

</details>

![Eight tokens with their BIO tags. Ada Obi is blue and Port Harcourt is green.](images/nlp-ex61.svg)

## Worked example 2: two names side by side
<!-- bite: ef863962-9fa8-44f0-9303-42e690bed373 -->

Why do we need B? Can't we just write PER on every word of a person's name? Try it on *I told Musa Ada Obi is coming.*

With plain labels, three words in a row are PER:

| Token | I | told | Musa | Ada | Obi | is | coming | . |
| :--- | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: |
| Plain | O | O | PER | PER | PER | O | O | O |
| BIO | O | O | **B-PER** | **B-PER** | **I-PER** | O | O | O |

Read the plain row back. Is it one person called Musa Ada Obi? Or three people? Nobody can tell.

Now read the BIO row. There are two B's, so there are **two people**: *Musa*, and *Ada Obi*. The second B says "stop, a new name starts here".

![The same three words twice. With plain labels they melt into one block, and with BIO tags they are two people.](images/nlp-ex62.svg)

## A list of names
<!-- bite: 034f4d11-d05c-4171-baf4-baa637ba3677 -->

The easiest name finder is a list. Write down all the names you know, with their types, and look for them in the text.

> **A gazetteer is a list of known names with their types.**

It is an old word for a book of place names. You say it *ga-zet-teer*.

But some names hide inside longer names. Is *Lagos State University* the place *Lagos*, the place *Lagos State*, or a school? So we use one rule, **the longest match**:

1. Stand on a word. Try the longest piece that starts there, then a shorter one, then the word alone.
2. If a piece is on the list, mark it, and jump past it.
3. If nothing fits, the word is O. Move one word on.

![Lagos, Lagos State and Lagos State University inside one another, and only the longest is chosen.](images/nlp-longest.svg)

## Worked example 3: the longest match
<!-- bite: 1d4a2889-ec90-4a01-82f8-ff260789215a -->

Find the names in *Lagos State University is in Ojo.* The list has *Lagos* (LOC), *Lagos State* (LOC), *Lagos State University* (ORG) and *Ojo* (LOC). The longest name on it has 3 words, so we try 3 words, then 2, then 1.

| We stand on | We try | On the list? | What we do |
| :--- | :--- | :-: | :--- |
| Lagos | Lagos State University | **yes** | mark ORG, jump past it |
| is | is in Ojo · is in · is | no | O, one word on |
| in | in Ojo . · in Ojo · in | no | O, one word on |
| Ojo | Ojo . · Ojo | **yes** | mark LOC, jump past it |
| . | . | no | O |

The tags are **B-ORG I-ORG I-ORG O O B-LOC O**.

If we had tried the shortest piece first, we would have marked *Lagos* as a place, and the school would be lost.

![The sentence with one long orange block for the university and a green block for Ojo.](images/nlp-ex63.svg)

## Clues around a name
<!-- bite: d63fd525-2e03-456f-ad39-7654e03a50ca -->

A list is never complete. Every day a baby is named and a shop is opened! And a list can't choose between Dangote the man and Dangote the company. So we look at clues:

| Clue | Example | It hints at |
| :--- | :--- | :-: |
| a capital letter | *Zaria*, *Bola* | some name |
| the word before | *Mrs* Bello, *Alhaji* Musa | PER |
| the word before | *in* Zaria, *near* Zaria | LOC |
| the last word of the name | Zenith *Bank*, Eko *Hospital* | ORG |
| the word after | Bola *said* | PER |

A single clue can lie. *In* also comes before *Arsenal*, in *he plays in Arsenal's team*. So we count how often each clue is right, just like the taggers did.

$$P(\text{type} \mid \text{clue}) = \dfrac{C(\text{clue}, \text{type})}{C(\text{clue})}$$

$C$ means *the count of*. Read $P(\text{type} \mid \text{clue})$ as "the probability of the type, given the clue".

![A name with a question mark in the middle, and arrows from the word before, the word after and the capital letter.](images/nlp-nerclues.svg)

## Worked example 4: the man or the company?
<!-- bite: 2d8cba97-ec7f-447e-8ffa-98364c85bd0d -->

In a corpus that people have marked, *Dangote* comes 40 times: 28 times as ORG and 12 times as PER. Ten of the 40 have the word *Alhaji* in front, and 9 of those ten are PER.

Which type do we choose for *Dangote* alone, and which for *Alhaji Dangote*?

**What we know:** $C(\text{Dangote}) = 40$, $C(\text{Dangote}, \text{ORG}) = 28$, $C(\text{Alhaji Dangote}) = 10$, $C(\text{Alhaji Dangote}, \text{PER}) = 9$. **What we want:** $P(\text{ORG} \mid \text{Dangote}) = ?$ and $P(\text{PER} \mid \text{Alhaji Dangote}) = ?$

$$\begin{aligned}
P(\text{ORG} \mid \text{Dangote}) &= \dfrac{C(\text{Dangote}, \text{ORG})}{C(\text{Dangote})} &&\text{put the values in} \\
P(\text{ORG} \mid \text{Dangote}) &= \dfrac{28}{40} &&\text{divide} \\
P(\text{ORG} \mid \text{Dangote}) &= \mathbf{0.7}
\end{aligned}$$

$$\begin{aligned}
P(\text{PER} \mid \text{Alhaji Dangote}) &= \dfrac{C(\text{Alhaji Dangote}, \text{PER})}{C(\text{Alhaji Dangote})} &&\text{put the values in} \\
P(\text{PER} \mid \text{Alhaji Dangote}) &= \dfrac{9}{10} &&\text{divide} \\
P(\text{PER} \mid \text{Alhaji Dangote}) &= \mathbf{0.9}
\end{aligned}$$

Alone, the best guess is the **company**. After *Alhaji*, it is the **man**. One small word in front has turned the answer round.

![Two pairs of bars. Dangote alone leans to ORG with 0.7, and Alhaji Dangote leans to PER with 0.9.](images/nlp-ex64.svg)

## Is it right? Precision and recall
<!-- bite: e81cc492-29b0-40eb-80c2-3ef373bcd348 -->

To test a name finder, let it work on a text that people have marked already. Then compare **whole names**. A name counts as right only if the start, the end and the type are all right.

Two questions matter:

> **Precision is the share of the names that the system found that are right.**

> **Recall is the share of the true names that the system found.**

$$\text{precision} = \dfrac{\text{right}}{\text{found}} \qquad\qquad \text{recall} = \dfrac{\text{right}}{\text{true names}}$$

Think of fishing with a net. Precision asks: how much of what is in the net is really fish, and not old slippers? Recall asks: how many of the fish in the pond did you catch?

![A net and a pond. Precision looks inside the net, and recall looks at all the fish in the pond.](images/nlp-net.svg)

## F1: one number for both
<!-- bite: f30989b1-0a5b-4e99-a226-2aae3b1e986e -->

You can cheat on each of them alone. Mark only one name that you are sure of, and precision is perfect. Mark every word in the text, and you miss almost nothing. So we join the two numbers into one:

> **The F1 score is the harmonic mean of precision and recall.**

$$F_1 = \dfrac{2 \times P \times R}{P + R}$$

Here $P$ is the precision and $R$ is the recall. The **harmonic mean** is a kind of average that stays close to the smaller number. So both must be good before F1 is good!

For example, take a precision of 1 and a recall of 0.1. The ordinary average is 0.55, and that sounds fine. F1 is only 0.18.

More about these numbers is in [[machine-learning/05-model-evaluation/01-evaluation-metrics-1|Evaluation Metrics 1]].

![Bars for a precision of 1 and a recall of 0.1. The ordinary mean is at 0.55 and F1 is down at 0.18.](images/nlp-harmonic.svg)

## Worked example 5: score a name finder
<!-- bite: 8cb3a39b-848d-4528-8d07-846dcb711378 -->

The text is *Ada Obi left First Bank in Port Harcourt. Fish is cheaper in Kano.*

| True names | What the system found | Right? |
| :--- | :--- | :-: |
| Ada Obi (PER) | Ada (PER) | no, cut too short |
| First Bank (ORG) | First Bank (ORG) | yes |
| Port Harcourt (LOC) | Port Harcourt (LOC) | yes |
| | Fish (PER) | no, not a name |
| Kano (LOC) | Kano (LOC) | yes |

**What we know:** right = 3, found = 5, true names = 4. **What we want:** $P = ?$, $R = ?$, $F_1 = ?$

$$\begin{aligned}
P &= \dfrac{\text{right}}{\text{found}} &&\text{put the values in} \\
P &= \dfrac{3}{5} &&\text{divide} \\
P &= \mathbf{0.6}
\end{aligned}$$

$$\begin{aligned}
R &= \dfrac{\text{right}}{\text{true names}} &&\text{put the values in} \\
R &= \dfrac{3}{4} &&\text{divide} \\
R &= \mathbf{0.75}
\end{aligned}$$

$$\begin{aligned}
F_1 &= \dfrac{2 \times P \times R}{P + R} &&\text{put the values in} \\
F_1 &= \dfrac{2 \times 0.6 \times 0.75}{0.6 + 0.75} &&\text{multiply the first two} \\
F_1 &= \dfrac{1.2 \times 0.75}{0.6 + 0.75} &&\text{multiply} \\
F_1 &= \dfrac{0.9}{0.6 + 0.75} &&\text{add} \\
F_1 &= \dfrac{0.9}{1.35} &&\text{divide} \\
F_1 &= \mathbf{0.667}
\end{aligned}$$

Look at *Ada*. That one mistake hurts twice: it is a wrong name in the net, and the true *Ada Obi* is still in the pond.

![Two rows of names, the true ones and the found ones, with three green links between them.](images/nlp-ex65.svg)

## Why not just use accuracy?
<!-- bite: 0492a1a5-d115-4f88-83ef-48bac503733d -->

We scored the taggers with accuracy, the share of tokens that are right. For names, accuracy lies to us!

Take a text of 200 tokens, in which only 12 tokens belong to names. A lazy system writes O on every token, and never finds one name.

**What we know:** right tokens $= 188$, all tokens $= 200$. **What we want:** $\text{accuracy} = ?$

$$\begin{aligned}
\text{accuracy} &= \dfrac{\text{right tokens}}{\text{all tokens}} &&\text{put the values in} \\
\text{accuracy} &= \dfrac{188}{200} &&\text{divide} \\
\text{accuracy} &= \mathbf{0.94}
\end{aligned}$$

94% for doing nothing at all! Its recall is 0, and that tells the truth.

![A grid of 200 small squares. 188 are grey and 12 are coloured, and the coloured ones were all missed.](images/nlp-lazy.svg)

## A name finder in code
<!-- bite: cb994bb2-7184-47ca-bb11-73e9f55ff00e -->

Save this as `ner.py`, and run it with `python3 ner.py`:

```python
names = {                                   # the gazetteer
    "Lagos": "LOC",
    "Lagos State": "LOC",
    "Lagos State University": "ORG",
    "Ojo": "LOC",
}
LONGEST = 3

def tag(words):
    tags, i = ["O"] * len(words), 0
    while i < len(words):
        step = 1
        for size in range(LONGEST, 0, -1):  # the longest piece first
            piece = words[i:i + size]
            kind = names.get(" ".join(piece))
            if kind:
                step = len(piece)
                tags[i:i + step] = ["B-" + kind] + ["I-" + kind] * (step - 1)
                break
        i += step
    return tags

def f1(right, found, true):
    p, r = right / found, right / true
    return 2 * p * r / (p + r)

words = "Lagos State University is in Ojo .".split()
for word, t in zip(words, tag(words)):
    print(word, t)
print(f"F1 {f1(3, 5, 4):.3f}")
```

It should print:

```text
Lagos B-ORG
State I-ORG
University I-ORG
is O
in O
Ojo B-LOC
. O
F1 0.667
```

## Where lists and clues stop
<!-- bite: f8ed30e3-df15-4f0f-8b30-5b766b51fd53 -->

- **New names.** Nobody can keep a list of every person and shop in the world.
- **Lost capitals.** On WhatsApp people write *i saw ada in kano*, and the best clue is gone.
- **Names inside names.** *Lagos* sits inside *Lagos State University*, but BIO gives each word only one tag.

So real systems **learn** from marked text. A hidden Markov model can do it with the same Viterbi grid as before: the hidden states are now the BIO tags, and the step from O to I has probability 0. Today neural networks that read the whole sentence do it best. Their answers are still BIO tags, and they are still scored with F1.

![Three cards: a new shop, a message without capitals, and one name inside another.](images/nlp-nerlimits.svg)

## Common pitfalls
<!-- bite: 677b0b0e-f6a5-458b-9fa5-b3ad5191d829 -->

1. **Starting a name with I.** Every name starts with B, even if it has only one word.
2. **Leaving out the O tags.** Every token gets a tag, and the full stop does too.
3. **Counting half a name as right.** *Ada* for *Ada Obi* is wrong.
4. **Mixing up the two bottoms.** Precision divides by what was **found**. Recall divides by what is **true**.
5. **Trusting accuracy.** Most words are O, so a system that finds nothing still looks good.

## Practice — independent task
<!-- bite: 445ba928-19e1-4117-a0e0-fd1fd039be5f -->

1. Copy six sentences from a news story. Mark the names by hand with BIO tags. These are the true names.
2. Put half of the names into the list in `ner.py`, and run it on your sentences.
3. Count right, found and true names, and work out precision, recall and F1 on paper.

**Done when:** you have the three numbers, and can point to one name that was missed and say why.

## Check your understanding
<!-- bite: cd73f4eb-abfc-4cd0-b225-a094d5b576d0 -->

1. <!-- q: mcq id="01873662" -->
   Which of these is a named entity?

   - [ ] river
   - [x] River Benue
   - [ ] swimming

   <details><summary>Answer</summary>

   It is one real river, with its own name. *River* alone could be any river.

   </details>

2. <!-- q: mcq id="5e610471" -->
   Which row of tags is right for *Chioma Eze lives in Enugu*?

   - [ ] B-PER, B-PER, O, O, B-LOC
   - [ ] I-PER, I-PER, O, O, I-LOC
   - [x] B-PER, I-PER, O, O, B-LOC

   <details><summary>Answer</summary>

   *Chioma Eze* is one person, so the first word gets B and the second gets I. *Enugu* starts a new name, so it gets B.

   </details>

3. <!-- q: gap id="04ebcd81" answers="recall;precision" -->
   A system finds only 2 of the 10 true names, but both are right. Its ___ is low, and its ___ is perfect.

   <details><summary>Answer</summary>

   Recall, precision. It missed 8 names, but nothing that it found was wrong.

   </details>

4. <!-- q: open id="14604199" -->
   Why is accuracy a bad way to score a name finder?

   <details><summary>Answer</summary>

   Most tokens in a text are not in a name, so their tag is O. A system that writes O everywhere gets most tokens right and has a high accuracy, but it never finds one name.

   </details>

## Check your understanding: worked problems
<!-- bite: 814ed303-a526-4b72-a91d-422a62a97e25 -->

1. <!-- q: exact id="eecdca82" answer="3" -->
   How many names are in this row of tags? B-ORG, I-ORG, O, B-PER, B-PER, I-PER, O

   <details><summary>Answer</summary>

   Every B starts a new name. There are three B's, so there are **3** names: one organisation and two people.

   </details>

2. <!-- q: exact id="52348b31" answer="0.8" accept="80%|4/5" -->
   In a marked corpus, 25 names come right after the word *near*, and 20 of them are places. What is $P(\text{LOC} \mid \text{near})$?

   <details><summary>Answer</summary>

   **What we know:** $C(\text{near}, \text{LOC}) = 20$, $C(\text{near}) = 25$. **What we want:** $P(\text{LOC} \mid \text{near}) = ?$

   $$\begin{aligned}
   P(\text{LOC} \mid \text{near}) &= \dfrac{C(\text{near}, \text{LOC})}{C(\text{near})} &&\text{put the values in} \\
   P(\text{LOC} \mid \text{near}) &= \dfrac{20}{25} &&\text{divide} \\
   P(\text{LOC} \mid \text{near}) &= \mathbf{0.8}
   \end{aligned}$$

   </details>

3. <!-- q: exact id="c1dc1b0d" answer="0.75" accept="75%|3/4" -->
   A text has 20 true names. A system finds 16 names, and 12 of them are right. What is its precision?

   <details><summary>Answer</summary>

   **What we know:** right = 12, found = 16. **What we want:** $P = ?$

   $$\begin{aligned}
   P &= \dfrac{\text{right}}{\text{found}} &&\text{put the values in} \\
   P &= \dfrac{12}{16} &&\text{divide} \\
   P &= \mathbf{0.75}
   \end{aligned}$$

   </details>

4. <!-- q: exact id="cf7ebf68" answer="0.6" accept="60%|3/5" -->
   A text has 20 true names. A system finds 16 names, and 12 of them are right. What is its recall?

   <details><summary>Answer</summary>

   **What we know:** right = 12, true names = 20. **What we want:** $R = ?$

   $$\begin{aligned}
   R &= \dfrac{\text{right}}{\text{true names}} &&\text{put the values in} \\
   R &= \dfrac{12}{20} &&\text{divide} \\
   R &= \mathbf{0.6}
   \end{aligned}$$

   </details>

5. <!-- q: exact id="fdc9f426" answer="0.48" accept="48%" -->
   A system has a precision of 0.4 and a recall of 0.6. What is its F1 score?

   <details><summary>Answer</summary>

   **What we know:** $P = 0.4$, $R = 0.6$. **What we want:** $F_1 = ?$

   $$\begin{aligned}
   F_1 &= \dfrac{2 \times P \times R}{P + R} &&\text{put the values in} \\
   F_1 &= \dfrac{2 \times 0.4 \times 0.6}{0.4 + 0.6} &&\text{multiply the first two} \\
   F_1 &= \dfrac{0.8 \times 0.6}{0.4 + 0.6} &&\text{multiply} \\
   F_1 &= \dfrac{0.48}{0.4 + 0.6} &&\text{add} \\
   F_1 &= \dfrac{0.48}{1} &&\text{divide} \\
   F_1 &= \mathbf{0.48}
   \end{aligned}$$

   </details>

## Flashcards
<!-- bite: cdff97c7-09d2-4a86-96a2-3e1871f31ca3 -->

1. <!-- card: id="4e4329c8" --> What is named entity recognition?

   <details><summary>Answer</summary>

   The task of finding every named entity in a text and labelling it with its type.

   </details>

2. <!-- card: id="f05ea70e" --> What do B, I and O mean in BIO tagging?

   <details><summary>Answer</summary>

   Beginning of a name, inside a name, and outside all names.

   </details>

3. <!-- card: id="1973d827" --> What is a gazetteer?

   <details><summary>Answer</summary>

   A list of known names with their types.

   </details>

4. <!-- card: id="5c65d087" --> What is the difference between precision and recall?

   <details><summary>Answer</summary>

   Precision is right names divided by names **found**. Recall is right names divided by **true** names.

   </details>

5. <!-- card: id="01183af8" --> State the formula for the F1 score.

   <details><summary>Answer</summary>

   $F_1 = \dfrac{2 \times P \times R}{P + R}$, with precision $P$ and recall $R$.

   </details>

## Before moving on
<!-- bite: 878f5d9b-8a80-4455-a1a8-26d276486993 -->

You are done when you can, with the lesson closed:

- [ ] Write BIO tags for a sentence with two names side by side.
- [ ] Find names with a list and the longest match.
- [ ] Work out precision, recall and F1 from a list of names.

So far we have put labels on words that are already there. Can a computer also say which word comes **next**? Your phone keyboard does it all day long. **Next:** [[natural-language-processing/07-n-gram-language-models|N-gram Language Models]].

## Related
<!-- bite: 4bf3e123-ee30-4b3c-b979-42226875bd62 -->

- [[machine-learning/05-model-evaluation/01-evaluation-metrics-1|Evaluation Metrics 1]]: precision, recall and F1 for any classifier
- [[natural-language-processing/02-tokenisation|Tokenisation]]: where the tokens come from

## About this lesson
<!-- bite: 0d9abf73-0073-4c66-8f7a-0ebe954da804 -->

- **Not run yet:** `ner.py` hasn't been run, so its output here is what it should print, not what it printed. Listed in labs/README.md, "Labs not run yet".
- **Level:** Beginner in natural language processing. **Covers:** named entities and their types, BIO tagging, gazetteers with the longest match, clues, and precision, recall and F1 on whole names. For "Part-of-speech tagging and named entity recognition" in LAG-SSG 563. The counts are made up, so that they can be worked by hand. Every worked number is checked, and every picture drawn, by `scripts/diagrams/nlp_lessons.py`.
