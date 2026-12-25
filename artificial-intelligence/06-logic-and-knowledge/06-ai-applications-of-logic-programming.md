---
id: e3d80aab-4cb2-4922-b566-1d14e43c1775
---

# AI Applications of Logic Programming

**Logic programming is used in AI for grammars, databases, planning and expert systems.**

## Before you start
<!-- bite: 0597a765-e778-4a9d-90bf-0e92bdc39504 -->

Read [[artificial-intelligence/06-logic-and-knowledge/05-prolog|Prolog]] first. You need clauses, queries, unification and backtracking.

After this lesson you will be able to:

1. name four application areas of logic programming in AI;
2. read a definite-clause grammar and trace a parse as search over words;
3. answer database queries by joining facts through rules;
4. say honestly what executed the traces in this lesson.

## What AI applications of logic programming are
<!-- bite: 1d27febc-0788-4cf0-ae39-ccb7dc14121b -->

The engine never changes — clauses, unification, depth-first search for proofs. What changes is what the clauses *look like*.

## Four homes for the engine
<!-- bite: 5dd3e430-5106-44bf-9a63-1504eea12dec -->

Four shapes recur across AI:

1. **Natural-language parsing.** A grammar is a set of clauses, and parsing a sentence is proving that the words fit them. Definite-clause grammars write this directly in Prolog style.
2. **Deductive databases.** Tables become facts, queries become goals with joins: “which engineering staff does Ana manage?” is one goal against two tables.
3. **Planning.** States and operators can be clauses, and a plan is a derivation that transforms the start state into the goal — §07 builds the state-space version properly.
4. **Expert systems.** Specialists' rules are Horn clauses over observed symptoms; diagnosis is forward chaining, and §06's last lesson builds one end to end.

The worked examples trace the first two in full. No Prolog engine is installed or required in this lesson either: the runnable stand-in is a small Python parser below, and the database answers were computed by the same goal-directed search as [[artificial-intelligence/06-logic-and-knowledge/04-logic-programming|lesson 04]].

## Think of it like this
<!-- bite: 234cf3a3-a071-42de-a835-df22bb5e0f8b -->

Think of one reliable engine under four bonnet shapes. The grammar's bonnet turns words into a tree; the database's bonnet turns tables into answers; the planner's and the expert system's turn observations into actions and advice. Underneath, always the same motion: match against clauses, bind variables, backtrack.

**Where the analogy stops working.** A real engine swap is a weekend job. Here the “same engine” claim is exact only for the search core — parsing needs word-list bookkeeping grammars hide in notation, databases need joins that are just goals in disguise, and planners need state bookkeeping the next section adds. The shared core is real, but each application still earns its own chapter.

## Definite-clause grammars
<!-- bite: d5455c6d-770a-46c7-89c2-93612738d319 -->

A grammar rule uses `-->` instead of `:-`, read as “expands to”. The grammar for this lesson's examples:

```prolog
s  --> np, vp.
np --> det, n.
np --> name.
vp --> v, np.
vp --> vi.
det --> [the].
det --> [a].
n   --> [cat].
n   --> [dog].
name --> [ana].
name --> [ben].
v   --> [loves].
vi  --> [sleeps].
vi  --> [runs].
```

Parsing is search: cover the word list by expanding `s`, matching terminal words in order, exactly as goals match clauses. A successful cover leaves a **parse tree** — the proof of the sentence, as a tree of categories over words. A sentence with no cover has no proof, whatever its words are.

## Worked example 1: parsing “the cat sleeps”
<!-- bite: db12db52-0b8f-4b0c-80ba-70d1866dc004 -->

**What we know:** the grammar above and the word list `[the, cat, sleeps]`. **What we want:** its parse tree, or a verdict that none exists.

Expand `s`: need an `np` then a `vp`. Try `np --> det, n`: `det` consumes “the”, `n` consumes “cat”. Remaining words: `[sleeps]`. Expand `vp`: the verb-plus-object alternative needs two categories and only one word remains, so it fails; the intransitive alternative `vp --> vi` consumes “sleeps”. Word list empty: success.

**Answer: one parse**, the tree in the picture.

## Seeing example 1
<!-- bite: a09286e2-78ef-4d19-9f9a-81a479ff8133 -->

The parse tree of the sentence:

![A parse tree for the sentence the cat sleeps: the sentence splits into a noun phrase the cat and a verb phrase sleeps, with each word at the leaves.](../images/lg-dcg-parse.svg)

## Worked example 2: names, and a sentence that fails
<!-- bite: 15c6a35b-a118-4d8d-8513-c781df3bfdc9 -->

**What we know:** the same grammar. **What we want:** parses for `[ana, loves, ben]` and for `[the, ana, sleeps]`.

For the first: `np` by the name alternative consumes “ana”; `vp` by the verb-plus-object alternative consumes “loves”, then an `np` consumes “ben”. Words exhausted: **one parse**.

For the second: `np` must cover the opening. The determiner alternative needs a noun after “the”, but “ana” is a name, not a noun — that branch dies. The name alternative needs its first word to be a name, but the first word is “the” — that branch dies too. No `np` covers the start, so there is **no parse at all**: the grammar rejects the sentence outright.

## Seeing example 2
<!-- bite: 1706bd86-f735-4c0a-aa31-a1e437d5e038 -->

The successful parse, beside the failure just described:

![A parse tree for ana loves ben: the sentence splits into the name ana as noun phrase and the verb phrase loves ben, where loves takes ben as its object noun phrase.](../images/lg-dcg-parse2.svg)

## A logic database
<!-- bite: 5596a93c-d523-4faa-8264-a821a97e1887 -->

Tables are facts with predicate-shaped names. This lesson's database:

- `employee(E, D)` facts: (ana, sales), (ben, sales), (cy, eng), (dee, eng), (eli, ops).
- `manages(M, E)` facts: (ana, ben), (ana, cy), (cy, dee), (cy, eli).

A rule joins tables through shared variables:

```prolog
senior(M, E) :- manages(M, E), employee(E, eng).
colleague(X, Y) :- employee(X, D), employee(Y, D), X \= Y.
```

The goals run left to right: bind from the first goal, filter with the second. Inequality `X \= Y` is a test, not a unification — it succeeds when the two sides are already different.

## Worked example 3: a join query
<!-- bite: 72958c30-1d68-4293-add2-dfd9ea0bff8a -->

**What we know:** the tables and rules above. **What we want:** the answer to `?- senior(ana, Who).`

1. `manages(ana, Who)` against the facts binds Who = ben, then (on backtracking) Who = cy.
2. For ben: `employee(ben, eng)`? Ben's department is sales. Fail — backtrack.
3. For cy: `employee(cy, eng)` holds. Goal list empty.

**Answer: Who = cy, only.** The same join pattern answers `colleague(ana, Who)` with just ben (same department sales, different person), and `employee(Who, eng)` with cy, then dee, in fact order.

## Seeing example 3
<!-- bite: a4c0939f-0b7c-4bc2-9503-fb1837f0e172 -->

The two tables and the join's single survivor:

![Two database tables, employee with five rows and manages with four rows, beside the query senior(ana, Who) answering Who is cy because ben is in sales and is excluded by the engineering test.](../images/lg-logic-db.svg)

## Parsing in Python
<!-- bite: 3720dabd-7504-4af7-87ae-962ec9958be7 -->

The runnable stand-in for this lesson is a small grammar parser: the grammar as data, categories expanded left to right over the remaining words, every successful cover collected as a tree. No Prolog engine is installed or needed; this file does the parsing. Save it as `dcg.py` and run `python3 dcg.py`.

```python
GRAMMAR = {
    's': [['np', 'vp']],
    'np': [['det', 'n'], ['name']],
    'vp': [['v', 'np'], ['vi']],
    'det': [['the'], ['a']],
    'n': [['cat'], ['dog']],
    'name': [['ana'], ['ben']],
    'v': [['loves']],
    'vi': [['sleeps'], ['runs']],
}

def parse_cat(cat, ws):
    if cat not in GRAMMAR:
        return [((cat, ()), ws[1:])] if ws and ws[0] == cat else []
    out = []
    for prod in GRAMMAR[cat]:
        def rec(i, rest, acc):
            if i == len(prod):
                return [(acc, rest)]
            res = []
            for tree, rest2 in parse_cat(prod[i], rest):
                res += rec(i + 1, rest2, acc + [tree])
            return res
        for children, rest in rec(0, ws, []):
            out.append(((cat, tuple(children)), rest))
    return out

def parses(words):
    return [tree for tree, rest in parse_cat('s', list(words)) if not rest]

def show(tree, indent=0):
    print('  ' * indent + tree[0])
    for child in tree[1]:
        show(child, indent + 1)

show(parses(['the', 'cat', 'sleeps'])[0])
print('parses for [the cat sleeps]:', len(parses(['the', 'cat', 'sleeps'])))
print('parses for [ana loves ben]:', len(parses(['ana', 'loves', 'ben'])))
print('parses for [the ana sleeps]:', len(parses(['the', 'ana', 'sleeps'])))
```

## Parsing in Python: what it prints
<!-- bite: fae6e26a-8219-47be-9208-122f2a036e74 -->

Run it, and it prints:

```
s
  np
    det
      the
    n
      cat
  vp
    vi
      sleeps
parses for [the cat sleeps]: 1
parses for [ana loves ben]: 1
parses for [the ana sleeps]: 0
```

The tree is worked example 1, exactly; the counts confirm example 2, including the rejection. As in [[artificial-intelligence/06-logic-and-knowledge/05-prolog|lesson 05]], the *notation* is Prolog's grammar style, the *execution* is this Python parser — no Prolog engine was installed or consulted.

## Terms used in this lesson
<!-- bite: 3c0a563d-71ad-405a-9198-a560d9cc3d55 -->

1. **Definite-clause grammar**: This is a grammar written as clauses with `-->` (“expands to”), used as a parser by search.
2. **Parse tree**: This is the tree of categories over words that a successful parse builds — the proof that the sentence fits.
3. **Deductive database**: This is a database whose tables are facts and whose derived relations are rules, queried by goals.
4. **Join**: This is filtering one table's bindings through a second goal sharing a variable, as in worked example 3.
5. **Grammar ambiguity**: This is a sentence with more than one parse under a grammar; this lesson's grammar admits exactly one per accepted sentence.

## Common pitfalls and traps
<!-- bite: c1281c20-4f61-49ae-bd0f-369564889834 -->

- **Forgetting that parsing is search.** A failed branch (wrong `np` alternative) backtracks like any other goal; the first try is not the verdict.
- **Treating word order as decoration.** `[the, ana, sleeps]` fails outright: categories must cover the words in order, with nothing left over.
- **Expecting database answers sorted.** `employee(Who, eng)` answers in fact order (cy, then dee), because that is the search order.
- **Reading `\=` as unification.** Inequality tests two already-bound values; it does not bind variables.
- **Claiming a Prolog engine ran these traces.** The parse counts came from the Python parser above; the database answers from the same goal-directed search as [[artificial-intelligence/06-logic-and-knowledge/04-logic-programming|lesson 04]].

## Check your understanding
<!-- bite: e409f85b-b22f-4225-aa3c-296cc0ace680 -->

Try each one before you open the answer.

1. <!-- q: mcq id="9d0cd009" -->
   A parse tree from a definite-clause grammar is best read as:

   - [ ] a picture of the sentence's meaning
   - [x] a proof that the words fit the grammar
   - [ ] a list of the words in order
   - [ ] the grammar itself, drawn once

   <details><summary>Answer</summary>

   A proof: each node is a goal discharged by a clause, terminals are the words consumed, and success is the empty remainder.

   </details>

2. <!-- q: exact id="8bea842c" answer="1" -->
   Under the lesson grammar, how many parses does `[a, dog, runs]` have?

   <details><summary>Answer</summary>

   1: determiner-noun phrase “a dog”, then the intransitive verb phrase “runs”.

   </details>

3. <!-- q: gap id="81212b9d" answers="join" -->
   Answering `senior(ana, Who)` by filtering `manages` bindings through `employee(E, eng)` is a ___ of two tables.

   <details><summary>Answer</summary>

   A join: shared-variable filtering across facts, done by ordinary goal search.

   </details>

4. <!-- q: mcq id="46d0bfb1" -->
   In the grammar notation, `np --> det, n.` reads as:

   - [ ] np if det and n are facts
   - [x] np expands to a determiner followed by a noun
   - [ ] det and n expand to np
   - [ ] np is a query about det

   <details><summary>Answer</summary>

   Noun phrase expands to determiner then noun, consuming words left to right.

   </details>

5. <!-- q: open id="ea74e263" -->
   The parse counts printed in this lesson came from a Prolog engine — true or false? Explain.

   <details><summary>Answer</summary>

   False. No Prolog engine is installed or required here; the counts came from the Python grammar parser shown in the lesson, running the same search over the same grammar.

   </details>

## Check your understanding: worked problems
<!-- bite: e138571f-6862-4dd2-9604-9019362e837e -->

The lesson grammar and database are in force. Work each one before opening the answer.

1. <!-- q: exact id="9fbef90b" answer="0" -->
   How many parses does `[the, ana, sleeps]` have under the lesson grammar?

   <details><summary>Answer</summary>

   0. “The” needs a noun after it, but “ana” is a name; the name alternative cannot start with “the”. No noun phrase covers the opening words.

   </details>

2. <!-- q: exact id="7e821149" answer="cy" -->
   `?- senior(ana, Who).` — what is Who?

   <details><summary>Answer</summary>

   Cy: ana manages ben (sales, excluded) and cy (eng, kept).

   </details>

3. <!-- q: exact id="0dd2336d" answer="dee" -->
   `?- colleague(cy, Who).` — what is Who?

   <details><summary>Answer</summary>

   Dee. Cy is in eng; dee is the other eng employee, and the inequality test excludes cy herself.

   </details>

4. <!-- q: exact id="2a4e7c93" answer="2" -->
   `?- employee(Who, eng).` — how many answers are there, in total?

   <details><summary>Answer</summary>

   2: cy, then dee, in fact order.

   </details>

5. <!-- q: sketch id="dcc12b67" -->
   Draw the parse tree for `[a, dog, runs]` under the lesson grammar.

   <details><summary>Answer</summary>

   ![Answer parse tree for a dog runs: the sentence splits into the noun phrase a dog and the verb phrase runs, with each word at the leaves.](../images/lg-dcg-sketch.svg)

   **What to check in your drawing**

   - Root `s` with children `np` then `vp`.
   - `np` splitting into `det` (a) and `n` (dog).
   - `vp` splitting into `vi` (runs) — no object noun phrase.
   - Words in order at the leaves, nothing left over.

   </details>

## Practice — independent task
<!-- bite: b1bf8871-61f3-4d56-85fd-596521ff2f64 -->

Extend the grammar on paper, then in the parser:

1. Add adjectives: a production so that `[the, big, cat, sleeps]` parses, with `big` as an adjective category between determiner and noun.
2. Predict whether `[the, big, ana, sleeps]` parses, and why.
3. Add your adjective productions to the `GRAMMAR` dict in `dcg.py`, run it on both sentences, and compare.
4. On the database, predict `colleague(ben, Who)` before checking it against the rules by hand.

**Done when** both sentences' parse counts from the parser match your predictions, your adjective productions are stated as clauses, and the colleague answer names the department that decides it.

## Tradeoffs, limits and extensions
<!-- bite: 4ee66502-0b23-4090-8ebd-d84f2dafdec6 -->

Grammars scale badly without care: ambiguous sentences multiply parses, and naive backtracking re-parses the same spans repeatedly — real parsers add chart packing and probabilities this lesson omits. Logic databases inherit the same search costs, worsened by grounding: every variable ranges over every constant in its table. And the shared-core story has limits of its own: planning by clauses alone still needs the state bookkeeping of §07, and expert rules still need the elicitation and explanation discipline of the next lesson. The engine is general; each application still has to be engineered.

## Before moving on
<!-- bite: 9b013efe-213b-423d-86f2-1c30c2880f83 -->

You're done when you can read a grammar rule, trace a parse to its tree (or its rejection), answer a join query by hand, and state what actually executed the traces here.

Recap: logic programs earn their keep as grammars that parse by search, databases queried by joins, and — ahead — planners and expert systems. The clause shapes change; unification and backtracking do not. In this lesson every printed parse and answer came from Python stand-ins, honestly labelled, with no Prolog engine involved.

**Next:** [[artificial-intelligence/06-logic-and-knowledge/07-lisp|Lisp]] turns to the other classical AI language: lists as data, and recursion as the way programs about lists are written.

## Related
<!-- bite: 48062114-b23e-40e6-9cea-732763dc28bf -->

- [[artificial-intelligence/06-logic-and-knowledge/05-prolog|Prolog]]: the previous lesson, the notation and search underneath.
- [[artificial-intelligence/06-logic-and-knowledge/08-implementing-expert-systems|Implementing Expert Systems]]: the expert-system application, built end to end later in this section.

## About this lesson
<!-- bite: a6052df3-f87d-47d4-99da-368589b74d30 -->

**Level:** introductory to intermediate. Lesson 6 of section 06 (logic and knowledge). It covers where logic programs are used in AI — natural-language parsing with definite-clause grammars, deductive databases, and previews of planning and expert systems — with worked parses and join queries. No Prolog engine is installed or required: a Python grammar parser in the lesson is the runnable stand-in, and traces are labelled as such.

**Source:** planned from the SSG 524 (Automated Reasoning) outline in the [[old-unilag-systems-engineering/index|Old UNILAG Systems Engineering]] course guide. Every parse, count, database answer and quiz answer is computed and asserted by `scripts/diagrams/ai_logic.py`; the Python parser was extracted from this lesson and run, and its printed output matches the text.
