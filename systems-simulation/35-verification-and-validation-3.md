---
id: aa12fb41-e9dd-4de1-87b7-3a75ba2a9073
---

# Verification and Validation 3: Errors, Bounds of Validity and Credibility

**The limits of validation are that the decision to use a model can be wrong in three ways, and that a model is only ever valid over a range of conditions.**

## Before you start
<!-- bite: 9b41fd6f-64a6-4a2a-9dc9-4d84d3eae5f0 -->

You should have read [[systems-simulation/34-verification-and-validation-2|34 — Verification and Validation 2]].

After this lesson you will be able to:

1. name the Type I, II and III errors in V&V, whose risk each is, and how serious each is;
2. explain bounds of validity with the falling-object example;
3. explain why credibility stops being worth buying at some point.

## What the limits of validation are
<!-- bite: 5492168a-f8d9-4485-9097-4382f3309f1c -->

[[systems-simulation/34-verification-and-validation-2|Lesson 34]] validated and calibrated a model. But how can trusting it still go wrong? Validation can't make a model perfect. This lesson names the three decision errors. It then replaces the idea of "a valid model" with something more honest: a model is valid *over a range*. Finally, it looks at credibility as something you pay for, with a point where more isn't worth it.

## Think of it like this
<!-- bite: 9248ec63-4b51-4fb6-99ce-a6bd578330ca -->

Think of approving a used car. Reject a sound car because the inspection report reads badly and you lose a bargain (the seller's loss). Buy a lemon because the report was polished by a smooth talker and you are stuck with the repair bill (your loss). Or buy the sound family car and then try to race it on a track it was never built for (the approver's loss, for certifying the wrong job).

Those are the three V&V errors in order: a valid model unused, an invalid model used, and a valid model used for the wrong purpose. **Where the analogy stops working.** A car is valid or not for driving, full stop, while a model is valid only for stated purposes over stated input ranges — the second half of this lesson.

## Terms used in errors, bounds and credibility
<!-- bite: d0a2b60f-c1f5-4b51-bb35-5d7ca6970632 -->

1. **Type I error:** This is a valid model not being used because validation did not convince anyone; the risk falls on the model builder.
2. **Type II error:** This is an invalid model being used because validation was done wrongly but convincingly; the risk falls on the model user.
3. **Type III error:** This is a model valid for one purpose being used for a different one; the risk falls on the model accreditor.
4. **Bounds of validity:** This is the range of inputs over which the model is accurate enough for its stated purpose.

## Terms used in errors, bounds and credibility: trust
<!-- bite: 868d2841-334c-42d8-bb14-031cfb66b4bf -->

5. **Credibility:** This is how likely the model's results are to be accepted, built by V&V and accreditation at a cost.
6. **Accreditation:** This is official certification that a model is acceptable for a specific purpose, the accreditor's stamp from [[systems-simulation/33-verification-and-validation-1|lesson 33]].

## The three errors
<!-- bite: 461e8a4d-c54d-41e7-853a-f58a55bfb0a0 -->

| Error | What happens | Whose risk | How serious |
| --- | --- | --- | --- |
| Type I | A valid model isn't used, because validation didn't convince anyone | The model builder's | Less serious: wasted development cost and lost benefits |
| Type II | An invalid model is used, because validation was done wrongly but convincingly | The model user's | More serious: can lead to disaster, such as a collapsed bridge from a faulty load analysis |
| Type III | A model valid for one purpose is used for a different one | The model accreditor's | More serious, like Type II |

**Type III errors are common,** because a model that worked well for its original use gains a reputation for being valid everywhere. A factory model built to size the warehouse gets reused to plan maintenance, a question it was never checked for.

## Worked example 1: the warehouse model goes to maintenance
<!-- bite: f6f6d293-5d93-417c-8de8-96b3ad3e1daa -->

**Setup.** Trace the lesson's factory example decision by decision.

1. **Original purpose:** a model is built, verified and validated to size the warehouse. For that purpose it is valid.
2. **Reuse proposed:** the same model is offered to plan maintenance schedules, a question involving breakdown patterns it was never checked against.
3. **Verdict:** using it there risks a **Type III error** — valid for one purpose, used for another — unless its bounds and purpose are documented and the new use is revalidated.

## Seeing worked example 1
<!-- bite: 30bd2d34-2bf2-4164-8933-b6f482762afa -->

![A factory model built and validated to size the warehouse is later proposed for planning maintenance, a purpose it was never checked for: that reuse is a Type III error risk carried by the accreditor, unless its bounds of validity and intended purpose are documented and the new use is revalidated.](images/ss-33-type3-reuse.svg)

## Bounds of validity
<!-- bite: a6070ba0-3e5a-44c2-8c6b-5b79dbeeb65a -->

The aim of V&V isn't to declare "the model is valid". It is to find the range of inputs over which the model is accurate enough: its **bounds of validity**.

The textbook's falling-object example: three different models of height against time looked equally good when tested at a single time, or over a narrow range. Only testing across the full range of inputs the model would meet in real use showed which one was best.

So: **validate over the whole range of intended use, and write that range down.** Otherwise someone will reuse the model outside it, which is exactly a Type III error. This is the same idea as [[systems-simulation/05-modelling-2|lesson 05]]'s validity range for a fitted model.

## Worked example 2: three falling models, one honest test
<!-- bite: 438c082c-f71c-4fb2-a069-2c152fffaeaf -->

**Setup.** Trace the textbook falling‑object test as a decision procedure.

1. **Test at one time only:** three height‑against‑time models all match the measured height at that single instant, so the test cannot separate them.
2. **Test over a narrow range:** over a short time window they still look equally good; the curves have not had room to diverge.
3. **Test over the full intended range:** only across every time the model will meet in real use do the curves separate and show which model is actually best — then document that range as the bounds of validity.

## Seeing worked example 2
<!-- bite: 384fde5d-9c77-471d-86b7-0e3601f54b49 -->

![Bounds of validity on an input range: the shaded middle band is the range of inputs over which the model was validated and documented as accurate enough, while either side is outside its bounds, where reuse risks a Type III error.](images/ss-33-bounds-range.svg)

## Credibility costs money
<!-- bite: 41a48e0d-6288-46c9-a943-68844ebd99bb -->

**Credibility** is how likely the results are to be accepted. V&V and accreditation build it, and they cost money.

![Two curves against the amount of validation effort: the utility of the model rises quickly at first and then levels off, while the cost rises slowly at first and then faster and faster; the best point is where the gap between utility and cost is largest.](images/ss-credibility.svg)

Utility rises with credibility but with diminishing returns: the first tests teach you a lot, later ones less. Cost rises faster and faster. The project manager balances them, and stops adding credibility when the extra cost isn't worth the extra utility.

## Worked example 3: buying credibility round by round
<!-- bite: e157f988-0fb2-44e6-ab89-cd2bc56c5fa5 -->

**Formula.** Net benefit of stopping after each round $=$ cumulative utility $-$ cumulative cost; stop where the net stops rising.

**Knowns:** validation rounds cost cumulatively $10$, $25$, $45$, $70$ and buy utility $40$, $55$, $62$, $65$. **Want:** the net at each round and the stopping point $=?$

## Worked example 3 continued: round four destroys value
<!-- bite: 223ba4d9-30fe-4543-b0de-f5c6e2c15a61 -->

**Put in the values:** nets are $40 - 10 = \mathbf{30}$; $55 - 25 = \mathbf{30}$; $62 - 45 = \mathbf{17}$; $65 - 70 = \mathbf{-5}$.

Stop after round $1$ or $2$: the net gain is already maximal at $30$, utility is flattening ($55 \to 62 \to 65$) while cost accelerates. Round $4$ buys $3$ more utility for $25$ more cost — credibility past the point where it pays.

## Seeing worked example 3
<!-- bite: f4ed1e8d-5413-48f6-8a72-5684c2a75dea -->

![Credibility bought round by round: cumulative cost 10, 25, 45 and 70 against utility 40, 55, 62 and 65 gives net benefits 30, 30, 17 and minus 5, so stopping after round 1 or 2 maximises the net gain and round 4 destroys value.](images/ss-33-credibility-table.svg)

## Common pitfalls
<!-- bite: 575ca68a-228f-4d17-998b-28ba0152507f -->

1. **Mixing up Type II and III.** Type II: an invalid model is used. Type III: a valid model is used for the wrong job.
2. **Calling a model "valid" with no range.** Say valid *for what* and *over which inputs*.
3. **Endless validation.** Past a point, more credibility costs more than it gives.
4. **Blaming the builder for a Type II loss.** The risk table assigns Type II to the user and Type III to the accreditor; misassigning them misdirects the fix.
5. **Testing at one point and generalising.** Worked example 2's three models tie at a single time; bounds need the full intended range tested.
6. **Buying credibility past the peak.** Worked example 3's round $4$ spends $25$ to buy $3$: the curves, not enthusiasm, set the stop.

The model is now trusted within its bounds. The last step before the answer is reading its output properly. Next lesson covers output analysis: replications, confidence intervals and comparing designs.

## Limits: validity is a range with a price tag
<!-- bite: 8bd718b3-fefb-4c39-ad59-201be07f5e9a -->

- **No range, no validity claim.** "The model is valid" without its bounds invites exactly the Type III reuse of worked example 1.
- **Credibility and accuracy are different purchases.** Passing tests (accuracy) and being believed (credibility) cost separately; a manager buys both, consciously.
- **The error names are decision risks, not statistics.** [[systems-simulation/21-testing-random-numbers-1|Lesson 21]]'s Type I error (rejecting a true null) is a different use of the label from this lesson's builder‑risk Type I; context decides which is meant.

## Check your understanding
<!-- bite: f0099a7d-b3d5-473b-aeaf-98d33bc161bf -->

Try each one before you open the answer.

1. <!-- q: mcq id="cfeba8f4" -->
   A structural model passes a badly designed but convincing validation, and is used to approve a bridge that later fails. Which error is this?

   - [ ] Type I
   - [x] Type II
   - [ ] Type III
   - [ ] No error; it was validated

   <details><summary>Answer</summary>

   Type II: an invalid model was used because its validation was wrong but convincing. It is the model user's risk, and the most dangerous kind.

   </details>

2. <!-- q: mcq id="7a2cb71c" -->
   A traffic model validated for weekday rush hour is used to plan a stadium's match-day traffic. Which error risk is this?

   - [ ] Type I
   - [ ] Type II
   - [x] Type III
   - [ ] None

   <details><summary>Answer</summary>

   Type III: a model valid for one purpose, used for another it was never checked for. Match-day traffic is outside its bounds of validity.

   </details>

3. <!-- q: gap id="9745ab6d" answers="builder|model builder|builder's;user|model user|user's;accreditor|model accreditor|accreditor's" -->
   A Type I error is the model ___'s risk, a Type II error is the model ___'s risk, and a Type III error is the model ___'s risk.

   <details><summary>Answer</summary>

   Builder, user, accreditor.

   </details>

4. <!-- q: open id="5f944e4c" -->
   What are a model's bounds of validity, and why must they be documented?

   <details><summary>Answer</summary>

   The range of inputs over which the model is accurate enough. Writing them down stops someone later reusing the model outside that range, where it may be badly wrong, which would be a Type III error.

   </details>

5. <!-- q: open id="84137fea" -->
   Why might a project manager stop validating a model that could still be made more credible?

   <details><summary>Answer</summary>

   Utility rises with credibility but levels off, while the cost of each extra test keeps rising. Past some point another round of validation costs more than the confidence it adds is worth to the decision.

   </details>

## Check your understanding: worked problems
<!-- bite: ea6be842-b764-4b93-bf6f-dfde1af0cb63 -->

Name the error, bounds or arithmetic from the case itself first.

1. <!-- q: mcq id="4e6285fc" -->
   A well‑validated clinic model is shelved because its validation report was poorly presented, and the clinic loses a year of proven savings. Which error, and whose risk?

   - [ ] Type II, the model user's
   - [x] Type I, the model builder's — a valid model unused, development cost wasted
   - [ ] Type III, the accreditor's
   - [ ] No error; shelving is always safe

   <details><summary>Answer</summary>

   Type I: a valid model went unused because validation failed to convince, and that wasted‑development risk sits with the builder.

   </details>

2. <!-- q: exact id="24c15322" answer="20" -->
   A validation programme has bought utility $50$ at a cumulative cost of $30$. What is its net benefit so far?

   <details><summary>Answer</summary>

   Formula: net $=$ utility $-$ cost $= 50 - 30 = \mathbf{20}$.

   </details>

3. <!-- q: mcq id="bb7b3c5b" -->
   A traffic model validated for weekday rush hours is used to plan match‑day stadium traffic. The manager cites its validation certificate. What is missing?

   - [ ] A Type I error analysis
   - [x] The bounds of validity: match‑day inputs lie outside the validated range and purpose, so reuse needs revalidation
   - [ ] A faster computer
   - [ ] Nothing; the certificate covers all uses

   <details><summary>Answer</summary>

   The bounds: validated for one range and purpose, the model is unvalidated for match‑day inputs, and using it there is the Type III risk until it is checked for that use.

   </details>

4. <!-- q: open id="f276ae55" -->
   A manager faces validation rounds costing cumulatively $10$, $25$, $45$ for utilities $40$, $55$, $62$. Using net benefit, where should she stop, and what does she tell the team?

   <details><summary>Answer</summary>

   Nets: $40 - 10 = 30$; $55 - 25 = 30$; $62 - 45 = 17$. Stop after round $1$ or $2$, where the net peaks at $30$: round $3$ buys only $7$ utility for $20$ cost. She tells the team the model is credible enough for the decision at hand, documents its bounds of validity, and reopens validation only if the purpose or input range changes.

   </details>

## Before moving on
<!-- bite: a362737c-9306-4f01-ad6d-270ec58c4f65 -->

You can name the three errors, explain bounds of validity and weigh credibility against cost. **Next:** [[systems-simulation/36-output-analysis|36 — Output Analysis]].

## Related
<!-- bite: ba693b73-d79b-4dfb-a51c-0db63cd51c87 -->

- Previous: [[systems-simulation/34-verification-and-validation-2|34 — Verification and Validation 2]] — validation methods and the calibration loop.
- [[systems-simulation/index|Systems simulation map]]

## About this lesson
<!-- bite: 8d27c664-14c7-44e6-939c-d060bab2c2cc -->

**Level:** Intermediate. **Covers:** Type I, II and III errors, bounds of validity and the falling-object example, and the cost and utility of credibility.

**Where it sits:** part 3 of 3 on verification and validation.

**Source:** the author's own SSG 517 study notes, section 7. The factory and stadium examples are added for this lesson; the diagram comes from `scripts/diagrams/systems_simulation.py`.

Brought to standard on 2026-12-14: a question opening line, an everyday-picture bite and numbered terms lists; three traced worked examples (a warehouse model proposed for maintenance as a Type III risk, the falling‑object bounds test over a full range, and credibility bought round by round to a net‑benefit peak) each pictured from `scripts/diagrams/systems_simulation.py`, alongside the lesson's existing credibility curves; pitfalls extended from three to six, a limits bite, a Previous link in Related, and a worked-problems quiz taking the lesson from 5 to 9 questions. The Next hand-off to [[systems-simulation/36-output-analysis|lesson 36]] (Output Analysis) is verified against that untouched lesson.
