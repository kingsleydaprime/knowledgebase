---
id: 899548c4-641b-42fc-b770-3d9276e8c434
---

# Resources 2: Kinds of Resource and Why They Constrain the Schedule

**A project's resources are labour, equipment and materials, and each kind limits the schedule in its own way.**

## Before you start
<!-- bite: e838e24b-99bd-4082-b5ec-6245dd99022a -->

You should have read [[planning-and-scheduling/27-resources-1|27 — Resources 1]].

After this lesson you will be able to:

1. sort resources into labour, equipment and materials, and say which need levelling;
2. explain the significance of resource constraints on a schedule;
3. compare a time-constrained project with a resource-constrained one.

## What kinds of resources there are
<!-- bite: bae2845c-2532-4663-b69a-d99b51d25fdc -->

Workers, a hired digger, and bags of cement — which of these must never peak, and which can arrive in lumps?

The fence's histogram counted workers. But workers aren't the only thing in short supply. Three kinds of resource:

1. **Labour**: This is people, either salaried staff or hourly workers.
2. **Equipment**: This is machines and tools: a post-hole digger, a crane, scaffolding.
3. **Materials**: This is what goes into the work: wood, cement, paint.

Equipment and materials can be split once more:

1. **Construction items** are used and then removed: cranes, scaffolding, formwork.
2. **Installed items** stay in the finished work: generators, concrete, steel bars.

## Think of it like this
<!-- bite: e54045e0-a9b9-4f24-b4cd-699a8d94ab1c -->

Think of a toolshed you hire from. Workers you pay by the day, a digger you hire with transport to and from site, and cement you simply buy — three different kinds of "having" in a plan. Sending the digger away and bringing it back next week costs the transport twice, while cement arriving in one big delivery on Monday costs no more than the same cement trickling in daily.

**Where the analogy stops working.** A toolshed's items are passive; in a project, scarce resources actively *wait* activities out. The moment two jobs both need the one digger, logic alone stops deciding start times — availability does, and the finish usually slips.

## Terms used in kinds of resource
<!-- bite: 2c0b1a86-cd3e-4236-8b10-b21cf4f26a46 -->

1. **Resource**: This is anything an activity needs besides time — people, machines, or materials — counted here by kind.
2. **Construction item**: This is equipment used during the work and removed afterwards, such as a crane or formwork.
3. **Installed item**: This is something that stays in the finished work, such as a generator or steel bars.
4. **Demobilisation**: This is sending hired labour or equipment away from site, with its hire, transport and set-up costs charged again when it next returns.
5. **Resource-constrained scheduling**: This is fixing start times subject to resource availability, so competing activities queue for scarce resources and the project usually takes longer than CPM promised.

## Which resources need levelling?
<!-- bite: c9e382ea-40dd-4d52-b607-79d0e93611e8 -->

Not every resource is worth smoothing out.

1. **Hired labour and major equipment do.** Uneven demand wastes money: you pay to hire, bring to site and set up, then pay again when you send them away (demobilisation). A digger hired for day 2 and day 9 costs far more than one hired for two days in a row.
2. **Materials generally don't.** Delivery can be lumpy without much cost: 100 cubic metres of concrete one day, none the next week. The supplier delivers what you order when you order it.

So when the lessons ahead talk about smoothing a profile, think workers and big machines.

## Why resources constrain the schedule
<!-- bite: 1b75e816-0c9a-4f48-abcd-f1399b2947ba -->

Asked in 2019/20 and 2023/24 for 4 marks. Virtually every real project needs resources that are not always available in the right amount, and **availability decides when an activity can really start**. CPM ignores this. It lets every activity start as soon as its predecessors are done, so a CPM schedule can need more workers on some days than exist, which makes it impossible to carry out.

**Resource-constrained scheduling** takes availability into account. The usual result is a **longer** project, because activities that compete for the same resource must wait for each other, even if the logic says they could run together. Limits can also come from technical logic, physical space (only two crews fit in a room) or a single piece of equipment.

The fence showed this already: with only three workers, B and C can't both run on day 3, so one must wait.

## Time-constrained or resource-constrained?
<!-- bite: 19ead140-e47b-4220-85a7-d3fbcf5daeda -->

Every project has to decide which one gives way when they clash: the date, or the resources.

1. **Time-constrained project.** The end date is fixed. Resources are flexible: add more to hit the date. The typical tool is **resource smoothing**, moving non-critical work within its float to even out demand without moving the finish.
2. **Resource-constrained project.** The amount of resources is fixed. Time is flexible: a shortage delays the project. The typical tool is **priority rules** (heuristics), which decide which waiting activity gets the scarce resource first.

Example: a stadium needed for a tournament on a fixed date is time-constrained; the contractor hires as many crews as it takes. A church building its hall with volunteer labour is resource-constrained; it finishes when the volunteers can get it done.

The next lesson does smoothing and levelling. [[planning-and-scheduling/30-priority-rules-1|Lesson 30]] to [[planning-and-scheduling/33-brooks-algorithm-2|lesson 33]] do priority rules.

## Worked example 1: sorting the fence's resources
<!-- bite: 34668b49-5fde-4334-8b8f-08f3ce424301 -->

**The test.** Ask what the resource *is* — a person, a machine, or a thing consumed into the work — then whether it leaves with the finished fence or stays in it.

**Knowns:** the fence needs its crew, a hired post-hole digger for one morning, scaffolding for painting the gate, wood, cement for the posts, paint, and the gate itself.

**Want:** kind and subtype for each $=$ ?

| Resource | Kind | Subtype |
|---|---|---|
| The building crew | Labour | — |
| Hired post-hole digger | Equipment | Construction item (removed after) |
| Scaffolding | Equipment | Construction item (removed after) |
| Wood and cement | Materials | Installed (they stay in the fence) |
| Paint | Materials | Installed (it stays on the fence) |
| The gate | Materials (component) | Installed |

## Seeing worked example 1
<!-- bite: 0dc3cb26-4b69-4270-bf88-8b3fe32208f7 -->

![Three resource kinds with fence examples — labour (workers, the painter), equipment (digger, scaffolding) and materials (wood, cement, paint) — split below into construction items used then removed (crane, formwork) and installed items that stay in the work (generator, steel), with a caption that hired labour and big equipment need levelling while lumpy materials usually do not](images/ps-resource-kinds.svg)

## Worked example 2: what a split hire costs
<!-- bite: 732bb56a-9a2d-4176-be32-34ce7a9d4262 -->

**Formula.** Hire cost $=$ mobilisation per trip $\times$ trips $+$ hire per day $\times$ hire days.

**Knowns:** a digger costs $₦50{,}000$ to mobilise each trip and $₦20{,}000$ per hire day. Two digging days are needed, either split (day $2$ and day $9$) or consecutive.

**Want:** both costs, and the saving from levelling $=$ ?

| Arrangement | Mobilisation | Hire | Total |
|---|---|---|---|
| Split: day $2$ and day $9$ | $2 \times 50{,}000 = ₦100{,}000$ | $2 \times 20{,}000 = ₦40{,}000$ | $₦140{,}000$ |
| Consecutive: two days together | $1 \times 50{,}000 = ₦50{,}000$ | $2 \times 20{,}000 = ₦40{,}000$ | $\mathbf{₦90{,}000}$ |

Levelling the digger's days together saves $\mathbf{₦50{,}000}$ — the second mobilisation. That is exactly why hired equipment (and hired labour) gets smoothed, while a cement delivery arriving in lumps costs nothing extra to split.

## Worked example 3: which constraint gives way?
<!-- bite: e75b040f-770d-4293-8bfe-16bdffb56306 -->

**The test.** Ask which side is fixed: the date, or the resources? The fixed side names the project; the flexible side is what moves.

**Knowns:** (a) a wedding hall extension that must open for a booked wedding on a fixed Saturday; extra crews cost money but can be hired. (b) a community library built by volunteer labour on weekends, with no fixed opening date.

**Want:** the project type and its typical tool, for each $=$ ?

| Project | Fixed side | Flexible side | Type and tool |
|---|---|---|---|
| (a) Wedding hall | The date | Resources (hire crews) | **Time-constrained**; resource smoothing |
| (b) Volunteer library | The volunteers | The finish date | **Resource-constrained**; priority rules |

## Common pitfalls
<!-- bite: f563f2ed-ebe5-4fae-93b9-06df1f85270f -->

1. **Saying resource constraints shorten a project.** They usually lengthen it, because activities wait for each other.
2. **Levelling materials.** Lumpy delivery is usually fine; it's hired labour and equipment that cost money when uneven.
3. **Mixing the two project types.** Time-constrained: fix the date, flex the resources. Resource-constrained: fix the resources, flex the date.
4. **Sorting by price instead of by kind.** A cheap hired crane is still equipment, and expensive cement is still a material; kind decides the levelling question, not cost.
5. **Levelling every profile.** Smoothing materials deliveries spends effort where unevenness costs nothing (worked example 2 is the digger's story, not cement's).
6. **Calling the CPM date the resource-constrained date.** With limits binding, activities queue and the finish moves — the CPM time is the unconstrained lower bound, not the schedule.

## Limits: kinds guide effort, they do not schedule anything
<!-- bite: 61cd956d-4728-4f88-8fef-b886fb2405d3 -->

- **Availability is the real constraint.** Sorting resources into kinds tells you what to level; the schedule still has to respect how many actually exist, which [[planning-and-scheduling/30-priority-rules-1|lesson 30]] to [[planning-and-scheduling/33-brooks-algorithm-2|lesson 33]] handle with priority rules and Brooks' algorithm.
- **Space and logic also constrain.** Two crews may fit logically but not physically in one room, and a single machine can serialise a whole branch. Resource limits are broader than headcounts.
- **Materials can bite too.** Lumpy delivery is cheap only while storage and timing cooperate; perishable or just-in-time materials become constraints in their own right.

## Check your understanding
<!-- bite: 4cfc2282-ffc8-40e1-b50f-0e4c403eb102 -->

Try each one before you open the answer.

1. <!-- q: mcq id="2e7c0a95" -->
   Which of these is an installed item rather than a construction item?

   - [ ] Scaffolding
   - [ ] A tower crane
   - [x] A standby generator
   - [ ] Formwork

   <details><summary>Answer</summary>

   The generator stays in the finished building. The others are used and removed.

   </details>

2. <!-- q: mcq id="b6d84f13" -->
   Which resource usually gains the least from levelling?

   - [ ] Hired bricklayers
   - [ ] A rented excavator
   - [x] Sand delivered by tipper
   - [ ] A mobile crane

   <details><summary>Answer</summary>

   Sand, a material: uneven deliveries cost little. Hired labour and big equipment cost money to bring, set up and send away.

   </details>

3. <!-- q: mcq id="9f05e2c8" -->
   A firm must finish a polling-unit fit-out before a fixed election date, whatever it costs. What kind of project is this, and what tool fits?

   - [x] Time-constrained; resource smoothing, adding resources as needed
   - [ ] Resource-constrained; priority rules
   - [ ] Resource-constrained; resource smoothing
   - [ ] Time-constrained; crashing is impossible

   <details><summary>Answer</summary>

   The date is fixed and resources are flexible, so it is time-constrained.

   </details>

4. <!-- q: open id="5a31d7b6" -->
   Explain the significance of resource constraints in project scheduling.

   <details><summary>Answer</summary>

   Real projects rarely have unlimited resources, and an activity can only start when the resources it needs are free. CPM ignores this and may produce a schedule needing more resources at once than exist, which can't be carried out. Resource-constrained scheduling takes availability into account; activities competing for a resource must wait, so the project usually takes longer than the CPM duration. Ignoring this gives an over-optimistic finish date.

   </details>

## Check your understanding: worked problems
<!-- bite: 6f811be0-9e16-4de7-9398-181cf83a60b6 -->

Judge each case on its own facts, then compare your answer.

1. <!-- q: mcq id="19cdedbf" -->
   Steel bars are delivered to a site and cast into the columns of a building. What kind and subtype is the steel?
   - [ ] Labour; installed item
   - [x] Materials; installed item
   - [ ] Equipment; construction item

   <details><summary>Answer</summary>

   Materials, installed: the steel is consumed into the work and stays in the finished columns, unlike formwork, which is removed after casting.

   </details>

2. <!-- q: mcq id="ab3e410d" -->
   A school must renovate its hall during a fixed two-week holiday break; whatever it costs in extra crews, the hall must reopen on term day. What kind of project is this, and what is the typical tool?
   - [ ] Resource-constrained; priority rules
   - [x] Time-constrained; resource smoothing within float
   - [ ] Resource-constrained; resource smoothing

   <details><summary>Answer</summary>

   Time-constrained: the date is fixed and resources flex to meet it, so work is smoothed within float (extra crews hired as needed) rather than letting the finish slip.

   </details>

## Before moving on
<!-- bite: 20007be3-dbac-470d-a355-98e59a917d74 -->

You can sort resources, say which need levelling, and explain why limits lengthen projects. **Next:** [[planning-and-scheduling/29-smoothing-and-levelling|29 — Resource Smoothing and Levelling]].

## Related
<!-- bite: 0e368b8a-519f-4e39-8939-912b2a819c4e -->

- Previous: [[planning-and-scheduling/27-resources-1|27 — Resources 1]] — the loading histogram whose peaks this lesson's kinds explain.
- [[planning-and-scheduling/index|Planning and scheduling map]]

## About this lesson
<!-- bite: 75e04569-c7c1-4162-8962-00b90df3d5a6 -->

**Level:** Intermediate. **Covers:** labour, equipment and materials, which resources need levelling, why resources constrain the schedule, and time- against resource-constrained projects, through sorting, hire-cost and classification examples.

**Where it sits:** in part 7 (resources). Part 2 of 7 on resources.

**Source:** the author's own SSG 513 study notes, section 7 (including the MGMT 4135 slides on resource types). Brought to standard on 2026-12-13: an everyday picture, a terms list, three traced worked examples with a resource-kinds picture from `scripts/diagrams/planning_scheduling.py` (its hire-cost sums asserted there), pitfalls extended from three to six, a limits section, and a worked-problems set. Existing quiz ids are unchanged.
