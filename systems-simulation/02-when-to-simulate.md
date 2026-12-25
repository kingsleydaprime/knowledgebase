---
id: 1ce3803a-0891-465c-80e6-2ada5a4a5815
---

# When to Simulate

**The case for simulation is the argument for using it: some questions can't be answered by experimenting on the real system, and simulation answers them at a cost, so you use it only when nothing simpler would do.**

## Before you start
<!-- bite: 317854be-0165-4727-b105-bf20e6ca443d -->

You should have read [[systems-simulation/01-what-simulation-is|01 — What Simulation Is]].

After this lesson you will be able to:

1. give the seven reasons you often can't experiment on the real system;
2. group the advantages of simulation into four kinds, and name its three disadvantages;
3. say when simulation is the wrong tool.

## What the case for simulation is
<!-- bite: b30c01b5-50eb-4959-94e2-525653ce9764 -->

[[systems-simulation/01-what-simulation-is|Lesson 01]] said simulation is what you use when you can't easily study the real system. But why not just try it on the real thing? This lesson makes that precise. First, the reasons real experiments fail. Then what simulation gives you in return, what it costs, and the cases where you should not use it at all. Exams like to ask all three as lists, so each one is grouped to make it easy to remember.

## Think of it like this
<!-- bite: adac75e9-93b6-44f6-8ccb-a7fed5e817b7 -->

Imagine closing a busy city street on Monday morning to test a new one-way layout. By nine o'clock the whole centre is jammed, deliveries are late, and if the layout fails you have to change every sign back again. Simulation is testing that layout first in a model of the streets, where a jam costs nothing and every sign can be moved back with a keypress.

**Where the analogy stops working.** A street model only jams where you told it to: if your model assumes drivers obey every sign instantly, it will miss the real confusion at the first junction. Safe to run does not mean right about the real streets.

## Terms used in deciding to simulate
<!-- bite: 9b18fc57-e46e-4f42-a855-1c7aaaed10fa -->

1. **Experiment on the actual system:** This is trying a change on the real thing and measuring what happens there.
2. **Disruption:** This is the upset to normal life that a real experiment causes while it runs.
3. **Irreversible:** This means the change cannot be undone once it has been applied, like a tax policy on a whole economy.
4. **Sampling error:** This is the wobble in an answer that comes from using random runs, so each run gives a slightly different number.
5. **Time compression:** This is running time faster or slower than real time in a model, such as squeezing a year into seconds.

## Why not just experiment on the real thing?
<!-- bite: 2e2dba81-7589-4b51-9906-6f6b1e7d296c -->

Experimenting is the first way people learn about their world, but often it isn't possible. Seven reasons:

1. **Ethics:** it isn't acceptable. You can't cause a nuclear leak to measure how radiation spreads.
2. **Risk:** it is too dangerous. Testing a new way to control a reactor, an epidemic or a fire evacuation on real people could kill someone.
3. **Cost:** it is too expensive. Upgrading every switch in a large data network just to see what happens costs a fortune.
4. **Time:** it is too slow. The effect of a hunting season on wildlife takes years to show.
## Why not experiment: three more reasons
<!-- bite: 411921ad-4f37-40ac-b8aa-c3dc82440fdd -->

Three more reasons, and a way to remember all seven.

5. **Disruption:** it would upset normal life. Trying a new one-way street grid in the city centre jams traffic for everyone.
6. **Irreversible:** you can't undo it. A fiscal policy change on a whole economy can't be taken back.
7. **Impossible:** you can't manipulate a star, and you can't experiment on a building that doesn't exist yet.

A memory hook: **E**very **R**eal **C**hange **T**akes **D**ays, **I**s **I**rreversible, or **I**mpossible.

## The advantages of simulation
<!-- bite: 282c9228-5d49-4975-b337-998e42f3505e -->

There are 18 advantages. Grouped into four, they are easier to recall.

1. **Cheap, safe testing of decisions.** You check a decision artificially without committing resources. The real system isn't disturbed, a study costs far less than changing the real system, and design cycles get shorter.
2. **Flexibility.** The same model can be reused, its rules are easy to change, you can try special cases while it runs, it needs fewer simplifications than a formula, and you can compress or stretch time (a year in seconds, or a millisecond in slow motion).
3. **Understanding.** It helps you diagnose problems by showing how variables interact, find constraints (is this delay the cause of the problem or a result of it?), see *how* the system works rather than only predicting it, and show it all as an animation.
4. **Planning and training.** It prepares you for change by answering "what if" questions, helps you write requirements, and gives cheaper, less disruptive training than learning on the job.

## The disadvantages
<!-- bite: ed2ddf55-18cd-4378-be6a-5e5cbb41c71f -->

There are three, and the second matters most.

1. **Building models needs special training.** It is a skill, not just programming.
2. **Results are hard to interpret.** The inputs are random, so the outputs are random too. When you see a long queue in one run, it is hard to tell whether it comes from how the system is built or just from chance. [[systems-simulation/35-verification-and-validation-3|Lesson 35]] and [[systems-simulation/36-output-analysis|lesson 36]] deal with this using replications and confidence intervals.
3. **It can be time consuming and expensive.** Collecting data and building a credible model takes weeks.

## When simulation is not appropriate
<!-- bite: daeb7fe9-749b-448c-b840-44f4d8a383a7 -->

Don't simulate when:

1. common sense solves the problem;
2. it can be solved analytically, with a formula;
3. a direct experiment is cheaper;
4. the cost of modelling is more than the savings it would bring;
5. you don't have the resources or the time;
6. the data you need is missing;
7. the system is so complex that it can't be defined.

Notice that point 2 links back to the tree in [[systems-simulation/01-what-simulation-is|lesson 01]]: if the analytical branch works, take it.

## Where simulation is used
<!-- bite: c42a24ce-f19f-40c2-a1f6-f68622091e19 -->

You only need two or three examples per area in an exam.

1. **Manufacturing:** dispatching rules, batch sizes, cycle time and machine utilisation.
2. **Construction:** dam embankments, tunnel construction.
3. **Military:** recruiting, controllers for underwater vehicles.
4. **Logistics and transport:** rail capacity, airport passenger flow, toll plaza design, flight schedules.
5. **Business processes:** gate assignment at airports, workforce planning.
6. **Human systems:** human performance in complex systems, traffic control.

## Worked example 1: a large tax cut, traced to its reason
<!-- bite: 631d004b-86f3-47c8-a764-b8e0993769ce -->

**Setup.** A government wants to know how a large tax cut would affect the economy, unemployment and prices over the following years.

1. **Experiment on the real economy?** Apply the cut and watch. But once applied to a whole economy, the policy cannot simply be taken back.
2. **Blocking reason:** irreversible. The experiment changes the thing being measured, for good.
3. **Decision:** model the economy first, try the cut in the model, and only then decide what to do for real.

## Seeing worked example 1
<!-- bite: c07eab95-6381-4746-b5ad-9d1b140969b0 -->

![A large tax cut traced to its blocking reason: a real experiment applies the policy to the whole economy and cannot be taken back, so the change is irreversible and the economy is modelled first.](images/ss-02-tax-trace.svg)

## Worked example 2: a new reactor control, risk and ethics
<!-- bite: 50ce6adb-626b-4bca-be7d-1174c789720a -->

**Setup.** Engineers have a new way to control a reactor, and a new evacuation plan for an epidemic. Both need testing before they are trusted.

1. **Experiment on the real reactor or the real town?** That is too dangerous: a failed control could kill people. Causing a leak or an outbreak just to measure it is also not acceptable.
2. **Blocking reasons:** risk, and ethics. The first says the people could be harmed; the second says the experiment must not be run at all.
3. **Decision:** simulation. Test the control and rehearse the evacuation on a model, where mistakes hurt nobody.

## Seeing worked example 2
<!-- bite: b66f957f-3f4c-4116-9a20-baa7e2169c32 -->

![Testing a new reactor control: running it on the real reactor is too dangerous and experimenting with real harm is not acceptable, so the control is tested on a simulation model first.](images/ss-02-reactor-branch.svg)

## Worked example 3: two cashiers, when not to simulate
<!-- bite: 88e17b34-8744-4ce9-8276-716ce0c1ac5b -->

**Setup.** A shop owner asks whether two cashiers serve customers faster than one. Arrivals and service follow the neat patterns a standard queueing formula needs.

1. **Check the simpler routes first.** Common sense will not give a number, and a direct experiment means hiring and measuring.
2. **Analytical route:** the queueing formula already answers this, directly and with no sampling error.
3. **Decision:** do not simulate. Simulation would cost more time and add random wobble to an answer the formula gives exactly.

## Seeing worked example 3
<!-- bite: 28de9abb-bf73-4e6c-b105-fc7872cdb7d8 -->

![The two-cashier question: because arrivals and service follow neat patterns, an analytical formula answers how much faster two cashiers are directly and without sampling error, so simulation is not appropriate here.](images/ss-02-cashier-trace.svg)

## Worked example 4: a hunting season, too slow to wait for
<!-- bite: b366e1a0-9fe1-4e97-a565-f6faebf22f5d -->

**Setup.** Wildlife managers want to know how a hunting season affects animal numbers over the years that follow.

1. **Experiment on the real population?** Change the season, then wait to see the effect. That takes years, while decisions are needed now.
2. **Blocking reason:** time. The real experiment is too slow, not wrong in principle.
3. **Decision:** simulation, with time compressed: years of births, hunting and deaths run through the model in seconds.

## Seeing worked example 4
<!-- bite: 5df79231-0782-45ab-930b-c3df5268291f -->

![The hunting season question traced to its blocking reason: a real experiment would take years to show its effect, so it is too slow, and a simulation compresses those years into seconds on a model.](images/ss-02-hunting-trace.svg)

## Common pitfalls
<!-- bite: 1bef718e-61fe-44a5-ba3e-3ea16432e117 -->

1. **Listing advantages with no example.** In a case question, tie each advantage to the case: "the hospital can test a new triage rule without risking patients".
2. **Forgetting the interpretation problem.** Random outputs mean one run proves nothing on its own.
3. **Simulating what a formula already answers.** It wastes time and adds sampling error.
4. **Naming a reason without tying it to the case.** Say why it blocks the experiment here: "irreversible, because the tax cut applies to the whole economy".
5. **Treating "safe to run" as "correct".** A simulation harms nobody, but wrong assumptions still give a wrong answer.
6. **Forgetting the cost of the model itself.** Data collection and building can take weeks, so check the savings before committing.

Now we know when simulation is worth it. Next lesson looks inside a system: the different types of system, and the five components every system is described with.

## Limits: when simulation still cannot save you
<!-- bite: a60fd72d-998b-44fa-863c-db51a2088cfc -->

- **No data, no model.** If the numbers the model needs are missing, simulation cannot invent them; it can only carry the gap into its answers.
- **Random answers need repetitions.** One run varies from the next, so a single long queue proves nothing about the system.
- **The seven reasons point away from reality, not towards truth.** Avoiding a dangerous experiment is right, but the model still has to be checked against the real system later.

## Check your understanding
<!-- bite: 57cb846c-94e4-4446-be84-044d1af1391a -->

Try each one before you open the answer.

1. <!-- q: mcq id="bad28052" -->
   A government wants to know how a large tax cut would affect the economy. Which reason against experimenting on the real system fits best?

   - [ ] Too slow
   - [x] Irreversible: once the policy is applied, it can't be undone
   - [ ] Impossible
   - [ ] Too expensive

   <details><summary>Answer</summary>

   Irreversible. A fiscal policy change on a whole economy can't be taken back, so you model it first.

   </details>

2. <!-- q: mcq id="c1bb530f" -->
   Which of these are disadvantages of simulation? Choose all that apply.

   - [x] Building models needs special training
   - [x] Outputs are random, so it is hard to tell a real effect from chance
   - [ ] It always disturbs the real system
   - [x] It can be time consuming and expensive

   <details><summary>Answer</summary>

   The first, second and fourth. Simulation does not disturb the real system; that is one of its advantages.

   </details>

3. <!-- q: mcq id="d03bf5a5" -->
   A shop owner asks whether two cashiers serve customers faster than one. Arrivals and service follow the neat patterns a standard queueing formula needs. Should you simulate?

   - [ ] Yes, simulation is always more accurate
   - [x] No, the analytical formula answers it more cheaply
   - [ ] Yes, because the system can't be defined
   - [ ] No, because simulation can't model cashiers

   <details><summary>Answer</summary>

   No. When a problem can be solved analytically, simulation is not appropriate: the formula is quicker and has no sampling error.

   </details>

4. <!-- q: open id="17bbd05d" -->
   Give the four groups of simulation advantages, with one example of each.

   <details><summary>Answer</summary>

   1. Cheap, safe testing of decisions: try a new factory layout without moving a single machine.
   2. Flexibility: change a rule and rerun, or compress a year into seconds.
   3. Understanding: see whether a delay causes a problem or results from it.
   4. Planning and training: answer "what if demand doubles?", or train staff on the model instead of on the job.

   </details>

5. <!-- q: open id="24606c03" -->
   A city wants to try a new one-way street grid in the city centre. Using two of the seven reasons, explain why it should simulate first.

   <details><summary>Answer</summary>

   Disruption: changing the real streets would jam traffic for everyone while the experiment runs. Cost: re-signing and re-marking roads, then changing them back if it fails, is expensive. A simulation lets the city compare grids without touching the roads.

   </details>

## Check your understanding: worked problems
<!-- bite: 69f9f3c7-339b-48e7-b93e-f0df30661faf -->

Decide from the reason in each case before you open the answer.

1. <!-- q: mcq id="e54081ce" -->
   A town wants to test whether a new bridge evacuation plan clears the town faster. Running the real evacuation on the whole town, with real families and real panic, is the proposal. Which reason blocks it best?

   - [ ] Too slow
   - [x] Risk: running it for real could harm people
   - [ ] Impossible
   - [ ] Too expensive to model at all

   <details><summary>Answer</summary>

   Risk. A full real evacuation can cause injuries and panic, so the plan is rehearsed on a model first.

   </details>

2. <!-- q: gap id="9944ea3d" answers="impossible;cost" -->
   Nobody can experiment on a star to see what happens inside it, so that experiment is ___. Replacing every switch in a large data network just to see what happens fails for a different reason: ___.

   <details><summary>Answer</summary>

   Impossible, then cost. A star cannot be manipulated, while the network upgrade can be done but would cost a fortune just to learn from it.

   </details>

3. <!-- q: open id="68b68aa1" -->
   A dam operator wants to test a new emergency spillway procedure. Trying it for real means opening the spillway on a full dam above a town. Give two of the seven reasons why the operator should simulate first, and say what the simulation gives instead.

   <details><summary>Answer</summary>

   Risk: a wrong opening could flood the town. Disruption: even a successful test sends a surge downstream and upsets everyone below the dam. Cost would also serve, since resetting a full dam is expensive. The simulation tests the procedure on a model of the dam and river, shows the downstream surge, and lets the operator change the procedure without touching real water.

   </details>

4. <!-- q: mcq id="7c1e8235" -->
   A fuel station queue follows the neat exponential patterns of the first queueing formula in this subject, and the question only asks for the average wait. What is the right tool?

   - [x] The analytical queueing formula
   - [ ] A simulation, because it is always more accurate
   - [ ] A scale model of the forecourt
   - [ ] A month-long experiment on the real station

   <details><summary>Answer</summary>

   The formula. When a problem can be solved analytically, simulation is not appropriate: it is slower and its random runs add sampling error.

   </details>

## Before moving on
<!-- bite: ba0a6e30-e9fd-42cc-9ce5-e8d2002bfc2e -->

You can say why real experiments often fail, what simulation gives and costs, and when not to use it. **Next:** [[systems-simulation/03-systems-and-their-components|03 — Systems and Their Components]]: the types of system and the five components used to describe one.

## Related
<!-- bite: 49417751-c373-4cad-8c28-887b0cadcc93 -->

- Previous: [[systems-simulation/01-what-simulation-is|01 — What Simulation Is]] — the tree of ways to study a system, and where simulation sits on it.
- [[systems-simulation/index|Systems simulation map]]

## About this lesson
<!-- bite: ec4529b3-07ef-4015-aed7-b64131abafc8 -->

**Level:** Beginner. **Covers:** the seven reasons real experiments fail, the advantages grouped in four, the three disadvantages, when simulation is not appropriate, and where it is used.

**Where it sits:** in part 1 (systems and models).

**Source:** the author's own SSG 418 and SSG 517 study notes, sections A and 1. The memory hook is added for this lesson.

Brought to standard on 2026-12-13: a question opening line, an everyday-picture bite and a numbered terms list, four traced worked examples (a tax cut, a reactor control, two cashiers and a hunting season) each pictured from `scripts/diagrams/systems_simulation.py`, pitfalls extended from three to six, a limits bite, a Previous link in Related, and a worked-problems quiz taking the lesson from 5 to 9 questions.
