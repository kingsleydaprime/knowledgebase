---
id: 18648c62-7dc9-4f6b-a750-30d4fb109cbc
---

# Trade Studies

**A trade study (trade-off analysis) is the formal method for choosing between design alternatives.**

## What a trade study is
<!-- bite: d2e7271f-451d-4c17-9a21-131e35ac1aad -->

What's the difference between "we went with Kubernetes" and a decision? A recorded reason. A trade study writes down the options, the criteria and the scores, so anyone can see why the choice was made, and redo it when things change.

## The method
<!-- bite: 99010b09-07de-4f73-b6a7-e0c368544b21 -->

1. **State the decision and the constraints** — what's being chosen, and what's non-negotiable
2. **Generate alternatives** — including "do nothing" and at least one you don't like
3. **Define criteria** from the requirements — measurable ones
4. **Weight the criteria** — *before* scoring
5. **Score each alternative**, with evidence
6. **Analyse sensitivity** — does the answer survive plausible changes?
7. **Record the decision and the reasoning**

**Steps 4 and 7 are where the value is.** Weighting before scoring stops you reverse-engineering weights to justify the answer you wanted. Recording the reasoning means that in two years, when circumstances change, you can tell whether the decision is still valid — instead of re-litigating from scratch.

## The matrix
<!-- bite: 7e25c345-029f-4d0b-9c3d-fcd9dda0a843 -->

| Criterion | Weight | Battery A | Battery B | Battery C |
|---|---|---|---|---|
| Energy density | 0.30 | 8 (2.4) | 6 (1.8) | 9 (2.7) |
| Cost | 0.25 | 6 (1.5) | 9 (2.25) | 4 (1.0) |
| Cycle life | 0.20 | 7 (1.4) | 7 (1.4) | 8 (1.6) |
| Safety | 0.15 | 9 (1.35) | 8 (1.2) | 5 (0.75) |
| Supply risk | 0.10 | 5 (0.5) | 8 (0.8) | 3 (0.3) |
| **Total** | | **7.15** | **7.45** | **6.35** |

B wins. **Now be suspicious of it**, because this table has four well-known ways of being wrong.

## How the matrix lies
<!-- bite: ad8ade37-84fd-4d8a-a83c-4386fd513b5d -->

**1. The weights carry the answer.** Move 0.07 from cost to energy density (0.37 and 0.18), and A wins, 7.29 to 7.24. Whoever sets the weights has effectively made the decision, and weights are usually chosen with far less rigour than scores.

*Defence: sensitivity analysis.* Vary each weight ±20% and see if the ranking holds. **If the winner changes under small perturbations, your study says the options are equivalent — not that B is best.** That's a real and useful finding, and it means you should decide on something the matrix isn't capturing.

**2. Scores are ordinal, dressed as ratio.** "8" for energy density and "8" for safety are not the same kind of number, and multiplying them by weights and adding assumes they are. A 9-vs-8 gap may be 1% or 50% in reality.

*Defence:* use real units where you can, normalise explicitly, and state what each point means.

**3. It hides a disqualifier.** C scores 5 on safety. If 5 means "fails a mandatory certification", C isn't a lower-scoring option — **it's not an option**, and its 6.35 total is meaningless.

*Defence:* apply **constraints first, as a filter**, before scoring anything. Requirements are pass/fail; only preferences get scored.

**4. It launders a decision already made.** The most common real-world failure. Someone has chosen, and the matrix is built to produce that answer — usually visible in the alternatives, which are the favourite plus two obviously weak ones.

*Defence:* generate alternatives before criteria, and include one a *critic* would propose.

## Sensitivity analysis, concretely
<!-- bite: 1a96374e-838e-46d8-a293-b417f4f8cfec -->

The thing that separates a real trade study from a decorated opinion:

- **Vary the weights** — does the ranking survive?
- **Vary uncertain scores** — score C's supply risk 3 or 6; does it matter?
- **Find the break-even** — *"A wins if energy density is worth more than 36% of the decision."* That's a far more useful output than a total, because it's a statement a stakeholder can actually rule on

**Report the break-even, not just the winner.** It converts an engineering result into a decision someone can own.

## Where costs actually live
<!-- bite: 5e3006e3-5cb7-4762-8ceb-96e96f8972c4 -->

**Purchase price is rarely the number that matters.** Total cost of ownership:

```text
TCO = acquisition + operating + maintenance + downtime + disposal
      − residual value
```

A cheaper component with a shorter service life and a harder replacement procedure is routinely more expensive over ten years.

**In software this is the entire "build vs buy" argument, and it's usually done badly.** The managed service costs $2,000/month and self-hosting is "free" — except the engineer-days to build it, the on-call burden, the upgrade work, the security patching, and the fact that the person who built it will leave. **Engineer time is the dominant term and the one most often excluded.**

## Recording it
<!-- bite: d11b7463-01ce-4fd9-94c6-50131f91addc -->

**A trade study nobody can find is a trade study that gets redone.** The software-native form is an **Architecture Decision Record** — one short file per nontrivial decision:

```markdown
# ADR-012: Use PostgreSQL for the primary datastore

## Status
Accepted — 2026-08-22

## Context
Need transactional integrity, relational queries, ~10k writes/s at peak.
Team has Postgres experience; no dedicated DBA.

## Decision
PostgreSQL, managed (RDS).

## Alternatives considered
- **MongoDB** — rejected: our access patterns are relational; joins in
  application code were the failure mode last time
- **DynamoDB** — rejected: access patterns not yet stable enough to
  commit to a partition key
- **Self-hosted Postgres** — rejected: no DBA; TCO higher once on-call
  is counted

## Consequences
+ Mature tooling, team knows it, strong consistency
− Vertical scaling ceiling; sharding later would be a project
− Vendor coupling to RDS-specific operations
```

**The "alternatives considered" section is the one that pays.** In eighteen months someone will ask "why didn't we use Dynamo?" — and this answers it in ten seconds instead of a three-day re-investigation.

This is exactly the `DECISIONS.md` habit in [[software-engineering/01-what-software-engineering-is|the engineering habits]], and it's the same instinct as [[concepts/01-best-practices/05-documentation-practices|documentation practices]].

## When not to run one
<!-- bite: aa349f14-341c-41e6-8b4b-1f66fb8af1eb -->

**The method costs more than the decision is worth, most of the time.** Reserve it for decisions that are expensive to reverse, and use judgement for the rest.

The useful test is **reversibility**: a decision you can undo in an afternoon should be made in an afternoon. A decision that commits a supplier, a schema, a public API or a factory tool deserves the full method. Amazon's *one-way vs two-way doors* is the same idea, and the common failure is treating two-way doors as one-way — deliberating for a fortnight over something you could have tried.

## Related
<!-- bite: 26c8a858-06c9-43f7-8dd6-6ff16f7acf37 -->
- [[systems-engineering/07-architecture-and-interfaces|architecture and interfaces]] — what you're choosing between
- [[systems-engineering/11-risk-and-failure-analysis|risk and failure analysis]] — quantifying the downside
- [[concepts/01-best-practices/05-documentation-practices|documentation practices]] — ADRs
- [[architecture/01-system-design-fundamentals/index|system design]] — trade-offs as the core skill

## About this lesson
<!-- bite: 3fa39e0d-6c26-4923-be29-b3d29cc9f579 -->

**Level:** Intermediate. **Covers:** Choosing between options defensibly — and the ways a weighted-scoring matrix lies to you.

*Source: [reference] — from the INCOSE handbook, NASA SE Handbook, and the ADR literature (Nygard).*
