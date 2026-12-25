---
id: a6d87bbb-34da-4b90-af2d-c09c6b1e2273
---

# Implementing Expert Systems

**An expert system can explain its answer by showing the rules it used.**

## Before you start
<!-- bite: 5d7a0453-de3f-4038-bf06-d11068630efd -->

Read [[artificial-intelligence/06-logic-and-knowledge/03-reasoning-with-knowledge|Reasoning with Knowledge]] first. You need forward chaining, rounds and Horn rules. The `Prolog` and `AI Applications` lessons are the neighbouring context, not prerequisites.

After this lesson you will be able to:

1. describe an expert system as knowledge base, inference engine and explanation;
2. turn elicited expertise into rules with recorded justifications;
3. run the plant-doctor system by hand and in Python, round by round;
4. explain a conclusion back to the observations, and handle a missing observation honestly.

## What an expert system is
<!-- bite: ebf9149a-31df-4d30-aed6-91341ee8cfc3 -->

An **expert system** captures a specialist's judgement in rules and applies them to a case at hand.

## The three parts
<!-- bite: a0163453-4314-445e-9bfb-1083fd6592ee -->

Its three parts are these:

1. **Knowledge base**: the elicited rules and facts — what the specialist knows, made explicit.
2. **Inference engine**: forward chaining from the case's observed facts, deriving conclusions round by round until nothing new appears.
3. **Explanation facility**: for any conclusion, the chain of rules and observations that derived it — the “why” behind the advice.

The running example is a plant doctor for a smallholding: observe symptoms on a plant, derive what disease they indicate, and recommend treatment. It is deliberately tiny — four rules — because every mechanism (elicitation, chaining, explanation, missing evidence) shows clearly at this size.

## Think of it like this
<!-- bite: c73ac273-5fb7-44cf-8809-9aa817d4183d -->

Think of a trainee agronomist shadowing an experienced farmer for a season. The trainee writes down rules of thumb (“yellow leaves with black spots — that is the blight”), then, faced with a new plant, checks its leaves against the notebook and works through the entries. Asked “why spray?”, the trainee opens the notebook at the page and shows the working.

**Where the analogy stops working.** A trainee improvises with judgement the notebook never recorded. The rule engine cannot: an observation nobody elicited a rule for — the wilting in this lesson — is simply unused, however suggestive it looks to a human.

## Eliciting knowledge into rules
<!-- bite: 49fe0acd-6aa1-4562-8cb3-d6fe56d5d259 -->

**Knowledge elicitation** is interviewing the expert (here, following the farmer through a season of diagnoses) and writing each judgement as a rule: observation patterns on the left, conclusion on the right, one rule per judgement. Each rule is named, so explanations can cite it. Elicitation is the slow, fallible part — experts skip steps they take for granted, and two experts disagree — which is why the knowledge base is tested against past cases before it is trusted.

For the plant doctor, elicitation produced four rules. Observations are recorded as facts about the case at hand: `leavesYellow`, `blackSpots`, `stemsSoft`, `rootsBrown`, `wilting`.

## Worked example 1: the knowledge base
<!-- bite: 8e02b8d6-d848-4b55-93b6-37cd1da8d091 -->

**What we know:** the farmer's judgements, written as the four rules in the picture. **What we want:** the rule list the engine will run.

Reading them as sentences: yellow leaves with black spots indicates late blight (R1); soft stems with brown roots indicates root rot (R2); late blight is treated by spraying fungicide (R3); root rot by draining the soil (R4). Diagnosis rules (R1, R2) consume observations; treatment rules (R3, R4) consume diagnoses.

**Answer: the four named rules**, exactly as pictured — that list, as data, is the knowledge base.

## Seeing example 1
<!-- bite: ee681609-6dd7-42f4-b67d-541100a0f962 -->

The elicited rules as cards:

![Four expert rules as cards: R1 leaves yellow and black spots give late blight, R2 soft stems and brown roots give root rot, R3 late blight gives spray fungicide, and R4 root rot gives drain soil.](../images/lg-expert-kb.svg)

## Worked example 2: running the engine
<!-- bite: 22757bf7-e8fc-4fb8-96c5-58d4026a63b7 -->

**What we know:** all five observations hold for this plant. **What we want:** everything derivable, round by round.

1. **Round 1.** R1 matches (yellow leaves, black spots): derive `lateBlight`. R2 matches (soft stems, brown roots): derive `rootRot`.
2. **Round 2.** R3 matches `lateBlight`: derive `sprayFungicide`. R4 matches `rootRot`: derive `drainSoil`.
3. **Round 3.** Nothing new matches. Stop: 9 facts known (5 observed, 4 derived).

Note `wilting`: no rule mentions it, so it sits unused — recorded evidence the current knowledge base cannot use. That is an elicitation finding for the next interview, not an engine failure.

## Seeing example 2
<!-- bite: aa3bfcc4-c958-4afe-96b3-c79c450b79eb -->

The rounds of the run:

![Forward chaining rounds for the plant doctor: five observed facts, round 1 derives late blight and root rot, round 2 derives drain soil and spray fungicide as treatments, and round 3 derives nothing new.](../images/lg-expert-rounds.svg)

## Worked example 3: explaining a conclusion
<!-- bite: 990ca6a4-e95f-4ac8-9c0c-c011e1c9eaf4 -->

**What we know:** the run above, with every derivation recorded. **What we want:** the answer to “why spray fungicide?”

The engine stored a **justification** for each derived fact: the rule used and the premises it matched. Unfolding `sprayFungicide`: R3 derived it from `lateBlight`; R1 derived `lateBlight` from the observed `leavesYellow` and `blackSpots`. The same unfolding for `drainSoil` goes through R4 and R2 to `stemsSoft` and `rootsBrown`.

**Answer: spray fungicide because late blight (R1: yellow leaves and black spots, both observed) triggers treatment rule R3.** Explanation is just the justification records read out loud — no extra reasoning.

## Seeing example 3
<!-- bite: cb5a09a0-5238-4768-9978-97f403083a5d -->

Both treatments explained back to observations:

![Two explanation trees: spray fungicide from late blight from the observed facts leaves yellow and black spots, and drain soil from root rot from soft stems and brown roots.](../images/lg-expert-explain.svg)

## Worked example 4: a missing observation
<!-- bite: a63927c4-f810-444f-a734-3260edbf6790 -->

**What we know:** the same plant, but black spots were never checked — not observed either way. **What we want:** what the system derives.

R1 now lacks a premise, so `lateBlight` is never derived, and R3 never fires: no spray recommendation. R2 and R4 are unaffected: `rootRot` and `drainSoil` still derive. The honest behaviour is to **ask for the missing observation** — the engine knows exactly which fact would unlock R1 — rather than guess.

**Answer: one diagnosis (root rot) and its treatment; late blight stays open pending the black-spots check.**

## Seeing example 4
<!-- bite: f7fce21e-3465-4133-ad91-aa2bfb157a47 -->

The incomplete case, with what is and is not derived:

![The plant doctor with black spots not observed: root rot and drain soil are still derived with ticks, while late blight and spray fungicide are marked never derived, with a note that the engine asks for the missing observation.](../images/lg-expert-missing.svg)

## The plant doctor in Python
<!-- bite: 8f8005fe-bc92-406d-8920-6a6eff3ff98e -->

The whole system — rules as data, forward chaining with justifications, explanation printed by unfolding them — fits in one file. Save it as `expert.py` and run `python3 expert.py`. No libraries are needed; the matching loop is [[artificial-intelligence/06-logic-and-knowledge/03-reasoning-with-knowledge|lesson 03]]'s forward chainer with a notebook attached.

```python
FACTS = {"leavesYellow", "blackSpots", "stemsSoft", "rootsBrown", "wilting"}
RULES = [("R1", ("leavesYellow", "blackSpots"), "lateBlight"),
         ("R2", ("stemsSoft", "rootsBrown"), "rootRot"),
         ("R3", ("lateBlight",), "sprayFungicide"),
         ("R4", ("rootRot",), "drainSoil")]

def run(facts):
    known = set(facts)
    just = {}
    rnd = 0
    while True:
        derived = {}
        for name, prem, conc in RULES:
            if conc not in known and all(p in known for p in prem):
                derived[conc] = (name, prem)
        if not derived:
            break
        rnd += 1
        print(f"round {rnd}: " + ", ".join(sorted(derived)))
        just.update(derived)
        known |= set(derived)
    return known, just

known, just = run(FACTS)
print("derived:", ", ".join(sorted(known - FACTS)))

def explain(fact, indent=0):
    if fact in just:
        rule, prem = just[fact]
        print("  " * indent + f"{fact} <- {rule} from {', '.join(prem)}")
        for p in prem:
            explain(p, indent + 1)
    else:
        print("  " * indent + f"{fact} (observed fact)")

print("Why sprayFungicide?")
explain("sprayFungicide")
```

## The plant doctor in Python: what it prints
<!-- bite: 39149f07-9c5b-49b0-bf52-145544d065e5 -->

Run it, and it prints:

```
round 1: lateBlight, rootRot
round 2: drainSoil, sprayFungicide
derived: drainSoil, lateBlight, rootRot, sprayFungicide
Why sprayFungicide?
sprayFungicide <- R3 from lateBlight
  lateBlight <- R1 from leavesYellow, blackSpots
    leavesYellow (observed fact)
    blackSpots (observed fact)
```

Rounds and explanations match the hand traces of worked examples 2 and 3 line for line. Remove `"blackSpots"` from `FACTS` and rerun: round 1 derives only `rootRot`, and no spray recommendation appears — worked example 4, mechanically.

## Terms used in this lesson
<!-- bite: e8055dd1-14f8-438c-bf99-ba047ef6b8c3 -->

1. **Expert system**: This is a program applying elicited specialist rules to a case, with explanations for its conclusions.
2. **Knowledge elicitation**: This is drawing rules out of a human expert into an explicit, testable list.
3. **Knowledge base**: This is the stored rules (and, per case, the observed facts) the engine runs on.
4. **Inference engine**: This is the forward-chaining loop that derives everything derivable from the case facts.
5. **Justification**: This is the recorded rule and premises behind each derived fact.
6. **Explanation facility**: This is the part that unfolds justifications into a why-chain a user can check.
7. **Case**: This is one set of observed facts — one plant, one patient, one application — run through the engine.

## Common pitfalls and traps
<!-- bite: e0bf30f1-9d1d-4a2d-a51d-1d4738d6cc4f -->

- **Skipping elicitation testing.** Rules that sound right in interview still fail on past cases; untested knowledge bases confidently mislead.
- **Treating unused observations as engine errors.** `wilting` fired nothing because no rule mentions it — that is a knowledge gap to take back to the expert.
- **Guessing past missing evidence.** Without `blackSpots` the honest output is one diagnosis plus a question, not a coin flip dressed as a conclusion.
- **Reading explanations as proof of correctness.** An explanation shows the chain faithfully; it cannot show the rules themselves were right.
- **Expecting degrees of belief.** These rules are all-or-nothing: a premise either holds or the rule does not fire. Weighing partial evidence belongs to the uncertainty lessons later in the subject, deliberately not built here.

## Check your understanding
<!-- bite: 2ad63fc5-df26-4276-b11b-e168f232f5ef -->

Try each one before you open the answer.

1. <!-- q: mcq id="7fe94fcc" -->
   The three parts of the expert system in this lesson are:

   - [ ] a database, a parser and a planner
   - [x] a knowledge base, an inference engine and an explanation facility
   - [ ] a grammar, a simulator and a printer
   - [ ] facts, queries and backtracking

   <details><summary>Answer</summary>

   Knowledge base (the elicited rules), inference engine (forward chaining), explanation facility (the unfolded justifications).

   </details>

2. <!-- q: exact id="1a64cf17" answer="2" -->
   In worked example 2, how many diagnoses (distinct diseases, not treatments) were derived in round 1?

   <details><summary>Answer</summary>

   2: late blight by R1 and root rot by R2.

   </details>

3. <!-- q: gap id="18a3652c" answers="justification" -->
   Each derived fact stores a recorded rule and premises — its ___ — which the explanation facility reads out.

   <details><summary>Answer</summary>

   Its justification, unfolded recursively down to observed facts.

   </details>

4. <!-- q: mcq id="f15e9249" -->
   With `blackSpots` unobserved, the system derives root rot and drain soil but not late blight, because:

   - [ ] round 1 stops early
   - [x] rule R1 needs both premises, and one is missing
   - [ ] the explanation facility blocks it
   - [ ] late blight was already ruled out

   <details><summary>Answer</summary>

   R1 needs `leavesYellow` and `blackSpots`; without the second premise it never fires, so R3 never fires either.

   </details>

5. <!-- q: open id="6f6def06" -->
   Why would the farmer's rule about wilting be missing from the knowledge base, and what would you do about it?

   <details><summary>Answer</summary>

   Elicitation captured the judgements that fired in the cases walked through; wilting alone decided nothing there. Take it back to the expert: either elicit the rule it belongs to and test it, or drop the observation as unused.

   </details>

## Check your understanding: worked problems
<!-- bite: 81a430ee-beb0-4818-a205-066dc90031ee -->

The plant-doctor rules are in force. Work each one before opening the answer.

1. <!-- q: exact id="7806518a" answer="2" -->
   Starting from the five observed facts of worked example 2, after how many deriving rounds does forward chaining reach its fixpoint?

   <details><summary>Answer</summary>

   2: diagnoses in round 1, treatments in round 2, then nothing new.

   </details>

2. <!-- q: exact id="1169cd35" answer="false" accept="no" -->
   With `blackSpots` removed from the facts, is `sprayFungicide` derived?

   <details><summary>Answer</summary>

   No. Late blight is never derived without both R1 premises, so treatment rule R3 never fires.

   </details>

3. <!-- q: exact id="5f677069" answer="9" -->
   In the full run, how many facts are known once chaining stops (observed plus derived)?

   <details><summary>Answer</summary>

   9: 5 observed facts and 4 derived (2 diagnoses, 2 treatments).

   </details>

4. <!-- q: mcq id="c76dd7bf" -->
   Removing `wilting` from the observed facts changes the derived set by:

   - [ ] losing root rot
   - [x] nothing — no rule mentions wilting
   - [ ] losing late blight
   - [ ] adding a new treatment

   <details><summary>Answer</summary>

   Nothing in the derived set: `wilting` is recorded but fires no rule, so the same four facts are derived either way.

   </details>

5. <!-- q: sketch id="2269644b" -->
   Draw the explanation tree for `drainSoil`: the conclusion at the top, each rule applied, and the observed facts at the leaves.

   <details><summary>Answer</summary>

   ![Answer explanation tree for drain soil: derived by R4 from root rot, which R2 derived from the observed facts soft stems and brown roots.](../images/lg-expert-sketch.svg)

   **What to check in your drawing**

   - Root `drainSoil`, child `rootRot` labelled with rule R4.
   - `rootRot` splitting into `stemsSoft` and `rootsBrown`, labelled R2.
   - Leaves marked as observed facts, not derived ones.
   - No spray-fungicide branch: it belongs to the other tree.

   </details>

## Practice — independent task
<!-- bite: d8c022a7-f7c0-48f6-8332-1f42fae971ca -->

Extend the plant doctor on paper, then in `expert.py`:

1. Elicit (invent, plausibly) one more disease rule using `wilting`, and one treatment rule for its disease. Add both to `RULES` in the code.
2. Run the full fact set and predict, before running, the new round-1 and round-2 outputs.
3. Ask the program why the new treatment follows, and check the explanation against your rule.

**Done when** the printed rounds match your prediction, the explanation unfolds to observed facts, and you can say which round each new conclusion appeared in.

## Tradeoffs, limits and extensions
<!-- bite: 6c2b705d-116b-481d-8789-54ba4f3e8659 -->

Rule-based expert systems are brittle in specific ways. Their knowledge is exactly what was elicited — gaps like `wilting` sit unused, conflicting experts produce conflicting rules, and a symptom never recorded cannot be weighed. Certainty is absent by design here: premises hold or not, so borderline evidence flips conclusions rather than softening them; handling degrees of belief is the uncertainty section's job, not this lesson's. Scale hurts too: hand-elicited rule sets grow tangled justifications long before they grow wise. What the architecture still offers, forty years on, is the part this lesson exercised: auditable conclusions, each traceable to named rules and named observations.

## Before moving on
<!-- bite: cd8e5f85-133d-443e-b1e2-e0868e5e50b0 -->

You're done when you can elicit rules into a named knowledge base, run forward chaining with justifications recorded, explain any conclusion back to observations, and say what the system honestly does when evidence is missing.

Recap: an expert system is elicited rules plus a forward-chaining engine plus explanations unfolded from recorded justifications. The plant doctor derives late blight and root rot in round 1, their treatments in round 2, asks rather than guesses when black spots go unchecked, and leaves wilting unused until elicitation catches up.

**Next:** [[artificial-intelligence/07-planning/01-planning|Planning]] changes the question from “what follows?” to “what sequence of actions gets me there?” — states, operators and search for a plan, opening the subject's planning section.

## Related
<!-- bite: 572fc7f6-ec75-4d79-8c20-9fd7ea63db00 -->

- [[artificial-intelligence/06-logic-and-knowledge/03-reasoning-with-knowledge|Reasoning with Knowledge]]: the forward chainer this system runs on.
- [[artificial-intelligence/06-logic-and-knowledge/06-ai-applications-of-logic-programming|AI Applications of Logic Programming]]: expert systems named there as an application area.

## About this lesson
<!-- bite: 24266e42-5c55-434f-963c-476818afb378 -->

**Level:** intermediate. Lesson 8 of section 06 (logic and knowledge). It covers knowledge elicitation, building a rule-based expert system (knowledge base, inference engine, explanation facility) on [[artificial-intelligence/06-logic-and-knowledge/03-reasoning-with-knowledge|lesson 03]]'s forward chainer, justification recording, missing-evidence behaviour, and a runnable plant-doctor adviser in Python. Certainty factors are deliberately not taught here — they belong to the reasoning-under-uncertainty section.

**Source:** planned from the SSG 524 (Automated Reasoning) outline in the [[old-unilag-systems-engineering/index|Old UNILAG Systems Engineering]] course guide. Every round, justification, derived set and quiz answer is computed and asserted by `scripts/diagrams/ai_logic.py`; the expert system was extracted from this lesson and run, and its printed output matches the text.
