---
id: a15b7eb1-6bdb-4285-b8a3-7a394322526f
---

# The Work Breakdown Structure

**A work breakdown structure (WBS) is a project's work split, level by level, into smaller pieces until each lowest piece is an activity small enough to estimate well.**

## Before you start
<!-- bite: 209ab0b6-450e-4fb7-bab8-0b5361b14039 -->

You should have read [[planning-and-scheduling/05-pmbok-2|05 — PMBOK 2]].

After this lesson you will be able to:

1. explain why a WBS comes before any schedule;
2. break a small project into a WBS down to activity level;
3. say what a WBS dictionary is and what it holds.

## What a work breakdown structure is
<!-- bite: 68f838bb-99c8-4640-9ce8-4e2c863f588f -->

"How long will the whole fence take?" — why does that question get a guess, while "how long to dig the holes?" gets an answer?

You can't schedule what you haven't listed. Ask someone "how long will the fence take?" and they guess. Ask them "how long to dig the holes? to buy the wood? to paint?" and the answers get much better, because small jobs are easier to picture than big ones.

That is the problem a WBS solves. The hardest part of planning a project is knowing how long each job will take and what it will cost. Wrong estimates are a leading cause of failed projects, and missed cost targets bring stress and blame between the client, the manager and the team. The WBS is the most useful tool for getting those estimates right.

It starts with the finished project at the top and splits it into major deliverables, then smaller deliverables, then work packages that a team can estimate, be given and be tracked against. You keep splitting a big, complicated task into smaller tasks until you reach a level that can't sensibly be split any further. Those lowest-level pieces are the **activities** that go into the network diagrams of part 3.

## Think of it like this
<!-- bite: 0667629a-7176-43d7-b788-6bb5780032fb -->

Think of cooking jollof rice for a party. "Cook the party food" is too big to time or price in one breath. "Buy the rice, peppers and chicken", "blend the peppers", "parboil the rice", "fry and simmer" — those you can picture, time and cost. Splitting the meal into jobs is what a WBS does to a project.

**Where the analogy stops working.** A recipe's jobs come in cooking order, but a WBS deliberately has no order: it is a tree of what will be delivered, not a sequence. The order — what must wait for what — comes later, in the network diagram. If your WBS has arrows showing sequence, you have drawn a network and called it a WBS.

## The fence and gate, broken down
<!-- bite: 0a5db9ad-0a39-4b1a-b951-4f82bd1c6a0a -->

Here is the fence and gate as a WBS. The whole project is at the top. The next level splits it by what is being produced: the fence, the gate, the paint job. The level under that holds the activities.

![A work breakdown structure tree: the Fence and gate project at the top splits into Fence, Gate and Painting; Fence holds A Dig holes, B Buy wood and D Erect fence; Gate holds C Buy gate and F Erect gate; Painting holds E Buy paint, G Paint fence and H Paint gate](images/ps-wbs-fence.svg)

## What each level of the tree does
<!-- bite: ee5db258-44ea-4c09-8744-f73be057dd7c -->

Each level of the fence's WBS has its own job. Count from the top: the whole project is Level 1.

![The fence and gate work breakdown structure with its three levels labelled down the side: Level 1 is the whole project, one box; Level 2 is the major parts, Fence, Gate and Painting; Level 3 is the eight activities A to H under them](images/ps-wbs-levels.svg)

Look at what each level does:

1. **Level 1** is the whole project. Nobody can estimate it well in one go.
2. **Level 2** is the major parts, the deliverables: fence, gate, painting.
3. **Level 3** is the activities: eight jobs, each with a person and a time. These are the eight lettered activities A to H that we'll schedule for the rest of the subject.

Every activity you later draw, estimate, crash or level starts its life as a box at the bottom of this tree.

## Two ways to split a work breakdown structure
<!-- bite: 9eb20f33-8ab0-4399-900e-947b65cc0321 -->

The whole project stays at Level 1 either way. What changes is how Level 2, the first split, is chosen.

1. **Deliverable-based** (the preferred and common way): the Level 2 boxes are summary deliverables, the major parts handed over. Each Level 3 box is a unique deliverable required to produce its summary deliverable. On the fence: Fence holds $3$ children, Gate holds $2$ and Painting holds $3$, so $3 + 2 + 3 = 8$ Level 3 boxes and $1 + 3 + 8 = 12$ boxes in all.
2. **Phase-based**: the Level 2 boxes are project phases, stretches of the work. Each Level 3 box is a unique deliverable inside its phase.

Either way, every Level 3 box is a deliverable, and a dictionary entry is created for every element in every leg.

![A deliverable-based work breakdown structure tree for the fence and gate project: Level 1, one project box, splits into three Level 2 summary deliverables, Fence with three children, Gate with two children and Painting with three children, eight children in all and twelve boxes in total](images/ps-wbs-deliverable.svg)

## The same fence split by phase
<!-- bite: 59665acb-fe68-4972-a4c7-68c84e89251a -->

Grouping the same eight activities by phase gives Procurement with $3$ children (B Buy wood, C Buy gate, E Buy paint), Building with $3$ (A Dig holes, D Erect fence, F Erect gate) and Finishing with $2$ (G Paint fence, H Paint gate) — again $3 + 3 + 2 = 8$ children and $1 + 3 + 8 = 12$ boxes. No activity has been added or dropped; the first split has changed, from parts handed over to stretches of the work, so a branch total now totals a phase rather than a deliverable.

Phase-based legs may repeat a short name across legs. The house example runs through five project phases, and Electrical sits under both Design and Procurement: two different pieces of work, each unique inside its own phase but sharing one short name across the tree. The codes in that figure start again in each leg, so the repeated Electrical boxes are told apart by their full code and leg, not by the name alone. Unique at Level 3 means unique within its Level 2 box, not unique across the whole tree. The fence activities carry no repeated name in either tree; the repetition belongs to the house figure.

![A phase-based work breakdown structure tree for the same fence and gate project: Level 1, one project box, splits into three Level 2 phases, Procurement with three children, Building with three children and Finishing with two children, the same eight activities regrouped, eight children in all and twelve boxes in total](images/ps-wbs-phase.svg)

## Terms used in the WBS
<!-- bite: 0cd64f2f-a12c-425a-8d9d-2e34d7f0a2ff -->

1. **Deliverable**: This is a product or result the project must hand over, such as the gate.
2. **Work package**: This is the lowest level of the WBS that is managed as one unit, with its own cost and owner. In a small project the work packages are the activities themselves.
3. **Decomposition**: This is the technique of splitting a piece of work into smaller pieces. Building a WBS is decomposition.
4. **WBS dictionary**: This is the document that explains every element of the WBS, so a vague box name can't be misread.

## The WBS dictionary
<!-- bite: db56341f-7193-43c7-818a-d1cd3e382204 -->

A box that says "Painting" can mean many things. Which colour? How many coats? Does it include the gate? The WBS dictionary answers that for every element.

It describes each element's milestones, deliverables, activities and scope, and sometimes its dates, resources, cost and quality requirements. The Project Management Institute (PMI) defines it as a "document that provides detailed deliverable, activity, and scheduling information about each component in the work breakdown structure".

For "G Paint fence" an entry might say: two coats of white exterior paint on all 40 metres; starts after the gate is up; two days; one painter; done when the owner signs off the finish.

## Core rules for a sound work breakdown structure
<!-- bite: d7cdebd4-0cd4-4cf5-bcb8-c33495043099 -->

1. **The 100% rule**: capture 100% of the project scope and nothing outside it. A missing piece surfaces later as unplanned extra work; pieces from outside the scope invite scope creep, agreed work quietly swelling with things nobody agreed to include.
2. **Deliverable-oriented**: name the outcome handed over, not the day-to-day action of the moment. "Gate" names a thing that will exist; "fit the gate on Tuesday" names a diary entry. Parent boxes stay as outcomes, while the lowest boxes hold the activities that produce them.
3. **Right depth**: most trees run to $3$–$5$ levels, deep enough to be clear and practical and no deeper. The fence stops at three rows of boxes — project, major parts, activities — because each bottom box already has one owner and can be timed and priced. Splitting past that point turns estimates into minute-by-minute clerical detail.
4. **Work packages at the bottom**: the lowest elements are the work packages from Terms used in the WBS, each assigned to one owner, estimated and tracked as one unit.

## How to build a WBS, step by step
<!-- bite: da545884-2c15-4d71-8e49-31c7d1c44d71 -->

Five steps take you from "build a fence" to a tree you can schedule:

1. **Review the scope.** Gather the requirements, goals and key deliverables with the stakeholders. For the fence: 40 metres of painted fence with a gate.
2. **Define the top-level branches.** Break the project into its major deliverables (or its phases). For the fence: Fence, Gate, Painting.
3. **Decompose into work packages.** Split each branch until every piece is clear enough to estimate and give to one owner. Fence becomes A Dig holes, B Buy wood, D Erect fence.
4. **Add WBS codes and dictionary details.** Number every element (1, 1.1, 1.1.1) and write down what each package includes. Painting is 1.3 and G Paint fence is 1.3.2: two coats, all 40 metres, one painter.
5. **Move to scheduling and budgeting.** The bottom boxes become the activities of the network diagram, the Gantt chart and the cost estimate, starting in [[planning-and-scheduling/08-network-diagrams-1|lesson 08]].

## Why estimating at the bottom works
<!-- bite: 38b8e350-e267-4149-b99a-fd467d370f11 -->

Estimating at the lowest level is what makes durations and costs believable. There are three reasons.

1. **Small jobs are easier to picture.** "Dig 20 holes" is a thing you can imagine doing; "build a fence" isn't.
2. **Nothing is forgotten.** Splitting forces you to ask "what else does this need?", and that is how "buy paint" gets onto the list.
3. **Totals roll up.** Add the costs of the boxes under "Gate" and you have the gate's cost; add everything and you have the project's.

The WBS works well when the whole project can be seen clearly at the start. When the far end of a project is still foggy, you plan it differently, and that's rolling wave planning in the next lesson.

## Worked example 1: counting the fence tree level by level
<!-- bite: 52444543-ae88-422c-93de-858f5949e080 -->

**The rule in words.** Count what each level holds, then check the bottom level against the activities you will schedule.

**Knowns:** the fence tree in the picture above — one project, three level-2 parts (Fence, Gate, Painting), and the activities under them.

**Want:** the boxes at each level, and the total $=$ ?

| Level | What it holds | Boxes |
|---|---|---|
| Level 1 | The whole fence and gate project | $1$ |
| Level 2 | Fence, Gate, Painting | $3$ |
| Level 3 | A, B, D under Fence; C, F under Gate; E, G, H under Painting | $3 + 2 + 3 = 8$ |
| **Total** | | $1 + 3 + 8 = \mathbf{12}$ boxes |

Meaning: twelve boxes, but only the eight at the bottom are estimable jobs. The higher boxes are never estimated directly; they inherit their totals from below, which is the next example.

## Worked example 2: rolling the fence costs up
<!-- bite: 08b4e4cc-a55b-4542-ac11-7d65e95756c6 -->

**The rule in words.** A branch total is the sum of the costs of everything under it, and the project total is the sum of the branch totals. Costs roll up because branches partition the work — nothing is counted twice and nothing is left out.

**Knowns:** example costs in thousands of naira for the eight activities: A ₦60,000, B ₦240,000, C ₦150,000, D ₦180,000, E ₦40,000, F ₦90,000, G ₦70,000, H ₦30,000.

**Want:** each branch total, and the project total $=$ ?

## Worked example 2 continued: the roll-up
<!-- bite: 4ef232cd-d8e4-495b-ae77-d684ee044dd1 -->

| Branch | Activities (thousands of naira) | Branch total |
|---|---|---|
| Fence | A $60$ + B $240$ + D $180$ | $\mathbf{480}$ |
| Gate | C $150$ + F $90$ | $\mathbf{240}$ |
| Painting | E $40$ + G $70$ + H $30$ | $\mathbf{140}$ |
| **Project** | $480 + 240 + 140$ | $\mathbf{860}$ |

![The fence work breakdown structure with example costs in thousands of naira on every box: A 60, B 240 and D 180 roll up to Fence 480; C 150 and F 90 roll up to Gate 240; E 40, G 70 and H 30 roll up to Painting 140, and the three branches roll up to a project total of 860](images/ps-wbs-rollup.svg)

In naira the project total is ₦860,000. Read the tree bottom-up in the picture: every parent box is exactly the sum of its children, so the estimate at the top is built from estimable pieces, never guessed in one go.

## Worked example 3: breaking down a classroom block
<!-- bite: 199ef2ee-8352-4946-9487-3218dc248f09 -->

**The rule in words.** Split by what will be handed over, level by level, until each bottom box has one owner and one clear duration.

**Knowns:** a classroom block to be handed over working and furnished.

**Want:** a three-level WBS $=$ ?

| Level 2 deliverable | Level 3 activities under it |
|---|---|
| **Structure** | Foundations; walls; roofing |
| **Finishes** | Plastering; painting; electrical wiring |
| **Outside** | Site clearing; path to the block |

Level 3 holds $3 + 3 + 2 = 8$ activities, so the tree has $1 + 3 + 8 = 12$ boxes, like the fence. Notice every box names a thing produced or a job that produces one — none of them says "in week 2" or "before the roof", because order is not a WBS's job. The dictionary would then say, for "electrical wiring", exactly which rooms, how many points, and who signs it off.

## Common pitfalls
<!-- bite: 72f5224d-572f-471b-bd53-b774f38d1ad3 -->

1. **Listing activities with no hierarchy.** A WBS is a tree, split level by level, not one long to-do list.
2. **Stopping too high.** "Build gate" is still too big to estimate well. Keep going until each box has one owner and one clear duration.
3. **Putting order into the WBS.** The WBS says *what*, not *in which order*. The order comes in the network diagram.
4. **Skipping the dictionary.** Vague box names cause arguments later about what was included.
5. **Splitting by date or by department instead of by deliverable.** "Week 1 work" and "the carpentry department" scramble the tree; split by the parts handed over, so branch totals mean something.
6. **Splitting past the work package.** Turning "dig holes" into twenty minute-by-minute rows buries the estimate in clerical detail. Stop where one owner can price and time the box.

## Limits: what a WBS cannot do
<!-- bite: ee165da9-10c9-4ff1-b6b1-9499ea4d903e -->

- **It assumes the scope can be seen.** When the far end of a project is genuinely foggy, a full bottom-level tree pretends to knowledge nobody has — the next lesson's rolling wave planning exists for exactly that case.
- **Costs roll up; durations do not simply add.** Branch costs add because money spent on parallel work is still money spent. Elapsed time does not add that way when branches run side by side; how long the project takes is a network question, from [[planning-and-scheduling/08-network-diagrams-1|lesson 08]] onwards.
- **A complete-looking tree can still miss work.** Splitting forces the "what else does this need?" question, but it cannot guarantee the answer. The dictionary and a walkthrough with the people who will do the work are the checks.

## Check your understanding
<!-- bite: a16b1a7d-361d-483e-8361-f2701f445eb5 -->

Try each one before you open the answer.

1. <!-- q: mcq id="8f3c2a61" -->
   What is the main reason for building a WBS before estimating a project?

   - [ ] It shows which activities must come first
   - [x] Small pieces of work can be estimated far more accurately than the whole
   - [ ] It replaces the need for a schedule
   - [ ] It shows the critical path

   <details><summary>Answer</summary>

   Small, well-defined pieces are easier to estimate, and splitting makes sure nothing is left out. Order and the critical path come later, from the network.

   </details>

2. <!-- q: gap id="1d74e0b9" answers="decomposition" -->
   The technique of splitting work into smaller and smaller pieces to build a WBS is called ___.

   <details><summary>Answer</summary>

   Decomposition.

   </details>

3. <!-- q: mcq id="b5e09d3f" -->
   A WBS box reads only "Electrical". Which document should explain exactly what that covers?

   - [ ] The Gantt chart
   - [ ] The network diagram
   - [x] The WBS dictionary
   - [ ] The risk register

   <details><summary>Answer</summary>

   The WBS dictionary gives each element's scope, deliverables and other details.

   </details>

4. <!-- q: sketch id="3a96e7c4" -->
   Draw a three-level WBS for "hold a birthday party", with at least three level-2 parts and at least two activities under each.

   <details><summary>Answer</summary>

   One possible answer: level 1 "Birthday party"; level 2 "Venue", "Food", "Guests"; level 3 under Venue: book hall, decorate hall; under Food: order cake, buy drinks; under Guests: write guest list, send invitations.

   What to check:
   - one box at the top for the whole project;
   - level 2 split by part or deliverable, not by date;
   - every level-3 box is one job you could give a time to;
   - no arrows showing order: a WBS is a tree, not a network.

   </details>

5. <!-- q: open id="c20e8f5a" -->
   Explain why a WBS reduces the risk of wrong cost estimates.

   <details><summary>Answer</summary>

   Wrong estimates are a major cause of project failure. A WBS splits the project until each piece is small enough to picture and price, so each estimate is more accurate; the splitting also brings out jobs that would otherwise be forgotten; and the total is built by adding up those pieces rather than guessed in one go.

   </details>

## Check your understanding: worked problems
<!-- bite: e26c6226-4427-4b98-af79-b9b5e56912bf -->

Work each one out on paper first, then type your answer.

1. <!-- q: exact id="b818530a" answer="300000" -->
   Under one branch of a WBS, three activities are estimated at ₦120,000, ₦85,000 and ₦95,000. What is the branch total, in naira?

   <details><summary>Answer</summary>

   A branch total is the sum of its children: $120{,}000 + 85{,}000 + 95{,}000 = \mathbf{₦300{,}000}$.

   </details>

2. <!-- q: exact id="58cca668" answer="650000" -->
   A project's three branches total ₦300,000, ₦200,000 and ₦150,000. What is the project total, in naira?

   <details><summary>Answer</summary>

   $300{,}000 + 200{,}000 + 150{,}000 = \mathbf{₦650{,}000}$.

   </details>

3. <!-- q: exact id="df82e594" answer="16" -->
   A WBS has 1 box at level 1, 3 boxes at level 2, and level-3 activities numbering 4, 3 and 5 under the three level-2 boxes. How many boxes are in the whole tree?

   <details><summary>Answer</summary>

   Level 3 holds $4 + 3 + 5 = 12$ boxes. The tree holds $1 + 3 + 12 = \mathbf{16}$ boxes.

   </details>

## Before moving on
<!-- bite: 1b108feb-b86e-4b93-9092-30bd6e7717f5 -->

You can break a project into a WBS and explain the WBS dictionary. **Next:** [[planning-and-scheduling/07-rolling-wave-planning-and-reserves|07 — Rolling Wave Planning and Reserves]].

## Related
<!-- bite: 921c7849-a030-4cd3-aa61-7a614262f4e7 -->

- Previous: [[planning-and-scheduling/05-pmbok-2|05 — PMBOK 2]] — Scope is the knowledge area this tree serves.
- [[planning-and-scheduling/index|Planning and scheduling map]]
- [[systems-engineering/index|Systems Engineering]]: breaking down whole systems, not just the work.

## About this lesson
<!-- bite: e7211d66-db75-4a28-91d8-de487d13f2b8 -->

**Level:** Beginner. **Covers:** why the WBS comes first, the fence and gate broken down, work packages, decomposition, the WBS dictionary and why bottom-up estimating works, with a cost roll-up worked example and a classroom-block breakdown.

**Where it sits:** in part 2 (breaking down the work).

**Source:** the author's own SSG 513 study notes, section 2. The fence's grouping into fence, gate and painting is added for this lesson; the eight activities are Class Exercise 2. The tree comes from `scripts/diagrams/planning_scheduling.py`. Brought to standard on 2026-12-13: an everyday picture, three worked examples (tree counts, the asserted cost roll-up picture in the same script, and a classroom block), pitfalls extended from four to six, a limits section, and a worked-problems set. Existing quiz ids are unchanged.
