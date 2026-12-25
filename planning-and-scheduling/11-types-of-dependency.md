---
id: 66f41d8d-4e9a-409b-a0da-a26fcac4ebf5
---

# Types of Dependency

**A dependency is the reason one activity must wait for another, and its type says whether that wait can ever be changed.**

## Before you start
<!-- bite: 3e52d1e6-211d-425b-93da-ae3ab3fb2c97 -->

You should have read [[planning-and-scheduling/10-network-diagrams-3|10 — Network Diagrams 3]].

After this lesson you will be able to:

1. name and explain the four types of dependency;
2. classify a given dependency, with a reason;
3. explain why discretionary dependencies must be written down.

## What a dependency is
<!-- bite: 657ae315-6ab9-45fc-baf0-683ceadfb448 -->

This waits for that — but why does it wait, and can the wait ever be changed?

Every arrow in a network diagram says "this waits for that". But arrows don't say *why*. The why matters, because some waits can never be changed, some are just the team's preference, and some depend on people outside the project. When the plan is late and you need to save time, you look first at the waits you are free to change.

The four types are decided by the project team when it puts the activities in order (activity sequencing). They appear in four past papers (2019/20, 2020/21, 2023/24, 2024/25), so learn each with an example.

## Think of it like this
<!-- bite: 6a765f3a-dd2b-4f3a-9954-53b4daca6d33 -->

Think of queuing at a busy food stall. The rice must actually cook before it can be served — that wait is physical, and no manager can shout it away. Serving the VIP table before the others is a choice the manager made on purpose. Waiting for the gas distributor's delivery is outside the stall's control. And the server portioning plates only after the cook finishes them is an internal sequence the stall controls itself.

A dependency is the reason behind any such wait, and the four types name the reasons: required by the work, chosen by the team, controlled by outsiders, or internal to the project.

**Where the analogy stops working.** A queue's reasons usually come one at a time, but a project wait can carry two types at once — "no wood, no fence" is both mandatory and external. And unlike a queue, a project's soft choices are written into the plan, where they can silently harden into rules nobody remembers choosing.

## Terms used in types of dependency
<!-- bite: eaff1023-e3f4-4e13-9ff5-ba94c97b2889 -->

1. **Dependency**: This is the reason one activity must wait for another. The arrow shows the wait; the type explains why it is there.
2. **Mandatory dependency**: This is a wait required by a contract or by the nature of the work itself. It is also called **hard logic**, because there is no way round it.
3. **Discretionary dependency**: This is an order the team has chosen because experience says it works better. It is also called **preferred logic** or **soft logic**, and it must be documented.
4. **External dependency**: This is a wait on something outside the team's control, such as a delivery or a permit.
5. **Internal dependency**: This is a wait between two activities that are both inside the project and under the team's control.

## Mandatory dependency
<!-- bite: a0e2b11b-dfdb-4707-8df1-0cdb6086e70c -->

A mandatory dependency is required by a contract or by the nature of the work itself, often by physics. It is also called **hard logic**, because there is no way round it.

Example: you can't erect the fence (D) before the holes are dug (A). You can't build the ceiling before the walls. You can't paint what isn't up.

These waits can't be removed when the project runs late.

## Discretionary dependency
<!-- bite: 73dbee94-59fc-4b07-b499-6cd96bad4f71 -->

A discretionary dependency is an order the team has chosen, because it is good practice or experience says it works better, not because the work demands it. It is also called **preferred logic** or **soft logic**.

Example: the team chooses to paint the fence (G) before the gate (H) so one painter can do both in a row. The gate could physically be painted first.

These must be **documented**, because they limit later options. Six months later, nobody remembers it was only a preference, and the team treats a soft wait as a hard one when it could have been changed to save time.

## External dependency
<!-- bite: 13c64e9d-f4ae-4f39-a2a3-2ebab447efdc -->

An external dependency links a project activity to something outside the team's control.

Examples: waiting for the supplier to deliver the wood; waiting for the estate association to approve the fence height; waiting for a government building permit.

The team can't speed these up directly, but it can plan around them: order early, chase the supplier, apply for the permit before it is needed.

## Internal dependency
<!-- bite: 5f1f3d92-ce6d-43ef-9a3d-9bd5a72e7719 -->

An internal dependency is a wait between two activities that are both inside the project and both under the team's control.

Examples: the team's own carpenter can't hang the gate until the team's own builders finish the fence. In software, testing can't start until the team's code is written.

## The four side by side
<!-- bite: 4814c8ee-290e-4c6e-8b71-4c51e286edaf -->

1. **Mandatory** (hard logic): required by contract or by the nature of the work. You can't build the ceiling before the walls.
2. **Discretionary** (preferred or soft logic): the team's chosen order, which must be documented. Painting rooms in a set order.
3. **External**: depends on something outside the team's control. A delivery or a permit.
4. **Internal**: between two activities inside the project. Testing after coding.

The four can overlap. "Erect fence after the wood is delivered" is external (the supplier) and also mandatory (no wood, no fence).

So far every wait has been "finish, then start". In practice a job can often start before the one before it finishes, and that is what precedence relationships describe, next lesson.

## Worked example 1: classifying the fence's waits
<!-- bite: 2e6d7e57-aa1c-4825-893b-0db212433706 -->

**The test.** Ask two questions of each wait: would the reverse order be impossible, or merely worse? And who controls the thing waited for — inside the team, or outside?

**Knowns:** three waits on the fence project — erecting the fence (D) after digging the holes (A); buying wood (B) after the supplier delivers it; painting the gate (H) after painting the fence (G), because one painter does both in a row.

**Want:** the type of each wait $=$ ?

## Worked example 1 continued: the fence waits classified
<!-- bite: 34e7e4ff-f6e9-4640-a3ee-a05ed9e8bfad -->

| The wait | Impossible the other way? | Who controls it? | Type |
|---|---|---|---|
| D after A | Yes — no holes, nothing to erect in | The team itself | **Mandatory, internal** |
| B after the supplier's delivery | Yes for the wood — no wood, no fence | The supplier, outside | **External, mandatory** |
| H after G | No — the gate could be painted first | The team chose the order | **Discretionary (soft), internal** |

## Seeing worked example 1 continued
<!-- bite: 74ab7f22-99ba-4663-a468-e3143c89655a -->

![Four types of dependency as four waits: dig holes then erect fence, labelled mandatory hard logic because the nature of the work requires it; paint fence then paint gate, labelled discretionary soft logic because it is the order the team chose; supplier delivers then buy wood, labelled external because it depends on people outside; and team builds fence then team paints it, labelled internal because both waits are inside the team](images/ps-dependency-types.svg)

Read the table by columns: the second column sorts mandatory from discretionary, the third sorts external from internal. One wait can answer both questions at once, which is why types overlap.

## Worked example 2: classifying a hospital installation
<!-- bite: 73560987-a2c2-4038-980f-75898bc32d70 -->

**The test.** The same two questions, on waits in a hospital.

**Knowns:** an X-ray machine is being installed. The machine must arrive before it can be mounted. The team's electricians wire the room after the team's builders finish the walls. The team chooses to test the west wing rooms before the east wing, though either order would work.

**Want:** the type of each wait $=$ ?

| The wait | Impossible the other way? | Who controls it? | Type |
|---|---|---|---|
| Mounting after the machine arrives | Yes — there is nothing to mount | The delivery firm, outside | **External, mandatory** |
| Wiring after the walls are finished | Yes — wires go in walls that exist | The project's own teams | **Internal, mandatory** |
| West wing tested before east wing | No — east first would also work | The team chose the order | **Discretionary (soft), internal** |

## Worked example 3: classifying a software project's waits
<!-- bite: 397b6b0d-e35c-4267-a6c7-191a8a2e3373 -->

**The test.** The same two questions once more, where documents and choices mix.

**Knowns:** a contractor outside the project is supplying a payment module. The team's testers cannot test the team's own code before it is written. The team plans deployment after user training, because experience shows trained users adopt faster, though deployment first is physically possible.

**Want:** the type of each wait $=$ ?

| The wait | Impossible the other way? | Who controls it? | Type |
|---|---|---|---|
| Integration after the contractor delivers the module | Yes — nothing to integrate yet | The contractor, outside | **External, mandatory** |
| Testing after the team's code is written | Yes — no code, nothing to test | The project team itself | **Internal, mandatory** |
| Deployment after user training | No — possible, just worse in experience | The team chose the order | **Discretionary (soft), internal** |

The discretionary row is the one to write down with its reason. Six months later, "deployment waits for training" will look like hard logic unless the plan says it was a choice — and choices are exactly what a late project may revisit.

## Common pitfalls
<!-- bite: 697feeaf-971e-4997-86e1-2fb4437235b1 -->

1. **Swapping mandatory and discretionary.** Ask: "would it be physically or legally impossible the other way?" If yes, mandatory; if it is only better, discretionary.
2. **Not saying why discretionary ones are documented.** The mark is for "because they limit later scheduling options".
3. **Thinking types can't overlap.** One wait can be both external and mandatory.
4. **Classifying by who is busy instead of why the wait exists.** The type describes the reason for waiting, not the activity at either end; ask the two test questions of the wait itself (worked examples 1 to 3).
5. **Treating internal as the opposite of mandatory.** They answer different questions — control versus necessity — so a wait between the team's own activities can be internal and mandatory at once, as testing after coding is.
6. **Writing a soft wait into the network with no note.** An unexplained arrow reads as hard logic to every later planner; the reason and the chooser's name belong beside discretionary arrows.

## Limits: types classify flexibility, not arrows
<!-- bite: 2e6c33f6-a6e8-47f1-9bf5-f61aa807c6d2 -->

- **The type does not change the arrow.** Mandatory and discretionary waits draw the same line in a finish-to-start network. What the type changes is whether a later planner may remove or reorder that wait — which is why documenting soft logic matters.
- **Borderline waits exist.** A practice that is "always done this way" may be habit, contract, or genuine necessity, and teams disagree. Say which test you applied — impossible the other way, or merely better — and the classification follows.
- **Contract terms can move a wait.** A discretionary order written into a signed contract becomes mandatory in effect, because breaking it is now a breach, not a preference. The label follows the obligation, not the original intention.

## Check your understanding
<!-- bite: 24e14fe3-9b64-48be-beb3-150232aef8e4 -->

Try each one before you open the answer.

1. <!-- q: mcq id="b0e27f4c" -->
   A building's roof cannot be laid until its walls are up. What type of dependency is this?

   - [x] Mandatory
   - [ ] Discretionary
   - [ ] External
   - [ ] None, it is a resource limit

   <details><summary>Answer</summary>

   Mandatory, or hard logic: the nature of the work requires it.

   </details>

2. <!-- q: mcq id="58d3a1e9" -->
   A project can't start drilling until the state government issues an environmental permit. What type of dependency is this?

   - [ ] Internal
   - [ ] Discretionary
   - [x] External
   - [ ] Mandatory only

   <details><summary>Answer</summary>

   External: it depends on a body outside the team's control. It is also mandatory in the legal sense, since the law requires the permit.

   </details>

3. <!-- q: gap id="e6c90b25" answers="soft|preferred" -->
   A discretionary dependency is also called preferred logic or ___ logic.

   <details><summary>Answer</summary>

   Soft logic.

   </details>

4. <!-- q: open id="1a7f4d03" -->
   Why must discretionary dependencies be documented?

   <details><summary>Answer</summary>

   Because they are the team's choice, not a necessity, and they limit later scheduling options. If they aren't written down, later planners treat them as fixed, and miss the chance to reorder those activities when the project needs to save time.

   </details>

5. <!-- q: open id="c4e8b296" -->
   Explain the four types of dependency, with one example of each from building a classroom block.

   <details><summary>Answer</summary>

   Mandatory: required by the work itself, such as the roof can't go on before the walls. Discretionary: the team's chosen order, such as plastering the left wing before the right. External: outside the team's control, such as waiting for the electricity company to connect the supply. Internal: between two project activities, such as the team's electricians wiring after the team's masons finish the walls.

   </details>

## Check your understanding: worked problems
<!-- bite: 12f2e0dc-bfd5-4194-8f7e-d8366ae4335a -->

Judge each wait on its own facts, then compare your answer.

1. <!-- q: mcq id="d6bc3d3d" -->
   A generator must be delivered by the supplier before the team can install it in a hospital. The team cannot install what has not arrived. What types describe this wait?
   - [ ] Discretionary and internal
   - [x] External and mandatory
   - [ ] Internal only

   <details><summary>Answer</summary>

   External and mandatory: the delivery is outside the team's control, and the reverse order is impossible — there is nothing to install.

   </details>

2. <!-- q: mcq id="bdf6034c" -->
   A team decides to paint the office corridors block by block in a set order, because one crew moving in a single direction wastes less time. The reverse order would work physically. What type is this wait between blocks?
   - [x] Discretionary (soft logic), internal
   - [ ] Mandatory (hard logic) only
   - [ ] External, because paint is bought outside

   <details><summary>Answer</summary>

   Discretionary and internal: the wait is the team's chosen order inside the project. It is possible the other way round, so it is soft logic — and because it limits later options, it should be documented.

   </details>

## Before moving on
<!-- bite: a044701e-ab32-4ea1-a2a5-ef69c63918b7 -->

You can name the four types, classify a dependency and explain why soft logic is written down. **Next:** [[planning-and-scheduling/12-precedence-relationships-1|12 — Precedence Relationships 1]].

## Related
<!-- bite: b739d92c-9e90-4603-a83a-f0cdef2c4dfb -->

- Previous: [[planning-and-scheduling/10-network-diagrams-3|10 — Network Diagrams 3]] — dummies fix how arrows are drawn; this lesson asks why they are there.
- [[planning-and-scheduling/index|Planning and scheduling map]]

## About this lesson
<!-- bite: b4b86ec8-68f0-472b-8c95-a51db763b186 -->

**Level:** Beginner. **Covers:** mandatory, discretionary, external and internal dependencies, with examples, pictured as four waits and classified in three traced examples (fence, hospital and software waits).

**Where it sits:** in part 3 (network diagrams).

**Source:** the author's own SSG 513 study notes, section 3. Brought to standard on 2026-12-13: an everyday picture, a terms list, the four-types picture from `scripts/diagrams/planning_scheduling.py`, three traced classification examples, pitfalls extended from three to six, a limits section, and a worked-problems set. Existing quiz ids are unchanged.
