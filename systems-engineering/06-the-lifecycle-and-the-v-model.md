---
id: 791052ed-dba0-4434-ad4b-bec9c45dd2c9
---

# The Lifecycle and the V-Model

**The lifecycle is the stages a big engineering project goes through from first idea to finished product, and the V-model draws those stages as a V.**

## What the V-model is
<!-- bite: b90de21a-8b19-499f-ad90-711c5cf33e9f -->

Why a V? Down one side you break the system into smaller parts; up the other you put it back together and test each level against the one opposite it. Projects like building a car, a plane or a hospital system follow this shape.

## The V
<!-- bite: 44a7b16f-da4c-45ae-9fdd-9decc4ad1508 -->

The field's most recognisable diagram. Decomposition down the left, integration up the right, and **each level of specification paired with the verification that proves it**:

```text
 Stakeholder needs ──────────────────────────► Operation & validation
   ↓                                                        ↑
   System requirements ──────────────────► System verification
     ↓                                                    ↑
     Architecture ──────────────────► Integration & testing
       ↓                                                ↑
       Subsystem design ────────► Subsystem testing
         ↓                                            ↑
         Component design ──► Unit testing
           ↓                                       ↑
           └────────── IMPLEMENTATION ─────────────┘
```

**The horizontal arrows are the point.** They aren't decoration — each says *this is the artefact that proves that specification was met.* You write the system-level test plan when you write the system requirements, not two years later.

**And that's the discipline the V actually enforces: if you cannot write the test now, the requirement isn't finished.** Everything else about the V is scheduling. This is the part worth keeping even if you never draw one.

**The asymmetry to notice:** defects are *injected* on the left and *found* on the right. The further apart injection and detection are, the more expensive the fix — which is the cost curve from [[systems-engineering/01-what-systems-engineering-is|note 01]] restated as a process.

## Verification and validation are different questions
<!-- bite: 2faba9d5-b464-4f0b-9071-5d0971fc1672 -->

The distinction the V makes visible, and the most-confused pair of words in the field:

- **Verification** — *did we build the thing right?* Against the specification.
- **Validation** — *did we build the right thing?* Against the actual need.

**A system can pass every verification and fail validation.** That's the Mars Climate Orbiter: correct against its spec, wrong against reality. It's also every product that meets its requirements and nobody wants → [[systems-engineering/09-verification-and-validation|note 09]].

## The lifecycle
<!-- bite: 46e719c1-433f-44fe-917e-73b719d35c00 -->

The V covers development. The **lifecycle** is the whole life, and ISO/IEC 15288 names the stages:

**Concept → Development → Production → Utilisation → Support → Retirement**

**The last three are where most of the money goes and most engineers never think.**

- A commercial aircraft flies for 30+ years; **support cost dwarfs purchase cost**
- Software: the maintenance phase is most of the total spend, and it's decided by choices made in a fortnight of design
- **Retirement is a real engineering problem** — decommissioning a nuclear plant, recycling a battery pack, migrating off a system 200 other systems depend on

**Design for the whole life, not the handover.** Concretely: maintainability, upgradability, diagnosability, and data migration are requirements, not afterthoughts. The software-shaped version of this argument is in [[software-engineering/01-what-software-engineering-is|what software engineering is]] — code is read and changed far longer than it is written.

## The V is not opposed to agile
<!-- bite: 342c8a68-2452-4248-9005-e88e14a8f038 -->

The common framing — *V-model is waterfall, agile is modern, pick one* — is wrong in both directions, and worth getting right because you'll meet both.

**The V describes relationships, not a schedule.** "This test verifies that requirement" is true whether you traverse it once over three years or forty times over three years.

The real variable is **how big a batch you push through**, exactly as in [[devops/12-sre-and-platform-engineering/01-how-delivery-practice-evolved|how delivery practice evolved]]. And batch size should follow the **cost of being wrong**:

| Cost of a wrong decision | Batch size | Example |
|---|---|---|
| A deploy | **Tiny** — iterate | Web app |
| A firmware update | Small | Connected device |
| A recall | Large | Car ECU |
| A launch | **Enormous** — one shot | Spacecraft |

**Nobody iterates a bridge, and nobody writes a 300-page requirements baseline for a landing page.** Both are the same principle applied to different economics.

**The hybrids that actually get used:**

- **Incremental V** — several passes, each a complete V over a subset of capability
- **Spiral (Boehm)** — repeated risk-driven cycles; *"identify the biggest risk, and do the work that retires it"*. Genuinely underrated as a general planning heuristic
- **Agile hardware** — software iterates weekly *within* a hardware V that iterates yearly. Very common in robotics and automotive, and the interface between the two cadences is the hard part
- **Digital twin / model-based** — iterate on a simulation cheaply, commit to physical build rarely → [[systems-engineering/10-mbse-and-modelling|MBSE]]

## Gates and reviews
<!-- bite: 7ed5b228-34c1-4c7d-b09b-c843d6d7f650 -->

Formal checkpoints where a project must demonstrate readiness to continue. The standard sequence:

| Review | Asks |
|---|---|
| **SRR** System Requirements | Are the requirements complete, verifiable, agreed? |
| **PDR** Preliminary Design | Does the architecture plausibly meet them? |
| **CDR** Critical Design | Is the detailed design ready to build? |
| **TRR** Test Readiness | Are we ready to test, with criteria agreed in advance? |
| **ORR** Operational Readiness | Ready for real use, with people trained and procedures written? |

**A gate's value is entirely in whether it can actually stop the project.** A review that has never returned "no" is a status meeting, and everyone in the room knows it — which is precisely why the pressure to pass a gate on schedule is the mechanism behind several famous disasters. *Challenger*'s O-ring discussion is the canonical study: the concern was raised, the decision was made anyway.

**The software analogue is a release gate or a change-approval board**, with the identical failure mode: it becomes a rubber stamp, and then people route around it → [[devops/12-sre-and-platform-engineering/03-platform-engineering|platform engineering]].

## Technology Readiness Levels
<!-- bite: d62c3994-9c53-46a5-8e04-3d29f2ef6dbe -->

NASA's 1–9 scale for how proven a technology is:

**1** basic principles → **3** proof of concept → **5** validated in relevant environment → **7** demonstrated in operational environment → **9** flight-proven.

**Its use is risk management, not vanity.** A programme depending on a TRL-3 technology with a fixed delivery date is a programme with an unfunded schedule risk, and saying so early is a systems engineer's job.

**Directly transferable to software:** "we'll use this new database" is a TRL question. Has *your team* run it in production under *your* load? If not, that's a risk with a mitigation (spike it, prototype it, keep a fallback), not a decision that's already been made.

## Related
<!-- bite: 211199a7-89a7-4795-8b5f-09eaf96c35ae -->
- [[systems-engineering/09-verification-and-validation|verification and validation]] — the right-hand side, properly
- [[systems-engineering/11-risk-and-failure-analysis|risk and failure analysis]] — what gates are looking for
- [[devops/12-sre-and-platform-engineering/01-how-delivery-practice-evolved|how delivery practice evolved]] — the same batch-size argument in software
- [[software-engineering/02-the-software-development-lifecycle|the SDLC]]

## About this lesson
<!-- bite: ee108d0a-a4ca-4b1c-882b-5a6ef60f6606 -->

**Level:** Beginner → Intermediate. **Covers:** The shape of a systems project, why the V is a V, and how it relates to agile without either being wrong.

*Source: [reference] — from ISO/IEC/IEEE 15288, the NASA SE Handbook, and INCOSE.*
