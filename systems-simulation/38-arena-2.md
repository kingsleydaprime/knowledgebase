---
id: 89d2fc15-1b93-46dc-b103-71b0a5172a47
---

# Arena 2: How Time Works and the Activity Diagram

**Arena's event calendar is the list of future events that Arena works through in time order, jumping the clock from one event to the next.**

## Before you start
<!-- bite: 4d290a24-85ed-4af0-89e5-066d29665d82 -->

You should have read [[systems-simulation/37-arena-1|37 — Arena 1]] and [[systems-simulation/11-discrete-event-simulation|11 — Discrete-Event Simulation]].

After this lesson you will be able to:

1. describe Arena's event calendar and its two processing phases;
2. name the five entity states and give an example of each;
3. draw an activity diagram and write pseudo-code for a single-server queue.

## What Arena's event calendar is
<!-- bite: 14e7f1d0-48d5-4ceb-af96-2352939ca721 -->

[[systems-simulation/37-arena-1|Lesson 37]] gave Arena's screen and modules. But how does Arena move time without a clock ticking? Arena hides the clock, but knowing how it works explains its behaviour and its debugger. This lesson opens the hood, then shows the **activity diagram**, the sketch you draw before building, which is the conceptual model of [[systems-simulation/33-verification-and-validation-1|lesson 33]] in picture form.

## Think of it like this
<!-- bite: 782a90a9-7e1d-4fd1-98ed-ab82ef229acf -->

Think of a station lampshade of departure boards being worked by one clerk with a pen. She advances the big clock straight to the next departure, updates that one train, and only then looks for the following departure — however many trains share the same minute, she deals with them one at a time, in order.

Arena's event calendar is that clerk: entity movement phase, then clock update phase, repeat. **Where the analogy stops working.** The clerk can glance ahead at several boards, while Arena commits to the earliest event on its calendar and learns nothing from the future — which is precisely why its behaviour is checkable by hand, as in worked example 1.

## Terms used in Arena time
<!-- bite: 991b481f-7982-4271-98c8-aa33bec0fefe -->

1. **Event calendar:** This is Arena's ordered list of scheduled future events, from which the clock always takes the earliest.
2. **Entity movement phase:** This is the phase where the active entity moves through modules until it hits a delay.
3. **Clock update phase:** This is the phase where the clock jumps straight to the next calendar event.
4. **Run controller:** This is Arena's tool for stepping, tracing and inspecting a run, the verification debugger of [[systems-simulation/33-verification-and-validation-1|lesson 33]].

## Terms used in Arena time: entity states
<!-- bite: 9196c6e9-8389-405a-a3a8-9cbbe38fbfe1 -->

5. **Time-delayed:** This is the state of waiting for a scheduled time, such as the end of a service.
6. **Condition-delayed:** This is the state of waiting for a condition, such as a free server, not for a time.
7. **Activity diagram:** This is the pre‑build sketch using circles for queues and resources and rectangles for activities.

## Worked example 1: the calendar at work on lesson 11's bank
<!-- bite: 8a3e8ed1-2d54-4eaf-9698-60922726122a -->

**Setup.** Trace Arena's two phases on the bank arrivals at $0$, $3$, $4$ minutes with $5$‑minute service ([[systems-simulation/11-discrete-event-simulation|lesson 11]]).

1. **Movement:** the arrival at $0$ is active, seizes the teller, and becomes time‑delayed until $5$; the clock jumps to $3$.
2. **Movement:** the $3$‑minute arrival is condition‑delayed (teller busy); clock to $4$, ditto. At $5$ the first customer departs and the queued second becomes active in the same moment, one entity at a time.

## How time moves
<!-- bite: 9ee194b7-86ad-4e0e-ba3a-d0a37030f6ad -->

1. Time jumps from one scheduled event to the next, using an **event calendar**, the same idea as the event list of [[systems-simulation/11-discrete-event-simulation|lesson 11]].
2. Processing alternates between two phases. In the **entity movement phase**, the active entity moves through modules until it hits a delay. In the **clock update phase**, the clock jumps to the next event on the calendar.
3. **Only one entity moves at a time,** even when many events share a moment.

## Seeing worked example 1
<!-- bite: 71e53739-e558-411b-8523-e376297f5ba1 -->

![Arena event calendar traces for the bank of lesson 11: the clock sits at 0, jumps to 3, 4, 5, 10 and 15, moving exactly one entity at each event while the calendar holds the future events in time order.](images/ss-36-event-calendar.svg)

## Worked example 2: one customer through the five states
<!-- bite: 1c6c1055-7cd7-4a49-b652-dabc6a45ce8d -->

**Setup.** Follow a single bank customer from creation to disposal and name her state at each moment.

1. **Time‑delayed then ready:** she is scheduled for arrival, then ready in that moment to move — but the teller is busy, so she becomes **condition‑delayed** in the queue.
2. **Active then time‑delayed:** seizing the teller makes her active, and service makes her time‑delayed until her scheduled finish. A **dormant** entity, by contrast, waits for special logic to wake it — none of the ordinary arrivals here.

## The five entity states
<!-- bite: 30ebbddd-5a98-4a5f-a171-499997dc63c2 -->

1. **Active:** the entity moving right now.
2. **Ready:** it could move now, and is waiting its turn in the same moment.
3. **Time-delayed:** it is waiting for a scheduled time, such as the end of its service.
4. **Condition-delayed:** it is waiting for a condition, such as a free server.
5. **Dormant:** it needs special logic to wake it up.

Two to remember: entities arriving from a CREATE start **time-delayed** (waiting for their arrival time), and a customer waiting for a busy server is **condition-delayed**.

## Seeing worked example 2
<!-- bite: da9de761-72dd-4c86-bb08-0c899ed15b38 -->

![One customer through Arena's five entity states: arriving time-delayed for its scheduled arrival, ready in the current moment, condition-delayed while the teller is busy, active while it seizes the teller and moves, then time-delayed in service until its scheduled finish; dormant entities wait for special logic to wake them.](images/ss-36-entity-states.svg)

## The run controller
<!-- bite: ddb8803d-abdd-40f0-8a48-c2fca965079b -->

The **run controller** lets you step through a run, trace entities and inspect variables. It is how tracing, stepping and breakpoints ([[systems-simulation/33-verification-and-validation-1|lesson 33]]) are done in Arena, so it is the verification tool.

## Worked example 3: the activity diagram
<!-- bite: 205c5c6d-71ba-43d6-ae43-84c3b4943401 -->

Draw the model before you build it. The symbols:

1. **Queues** are circles.
2. **Activities** are rectangles.
3. **Resources** are small circles.
4. **Arrows** show the flow of entities.
5. **Dashed arrows** show seizing and releasing a resource.
6. **Zigzag lines** show entities being created and disposed.

![An activity diagram of a single-server queue: a zigzag arrival line feeds a queue drawn as a circle, which feeds a service activity drawn as a rectangle, which leads to a zigzag departure line; a small circle for the server resource is joined to the service rectangle by dashed seize and release arrows.](images/ss-activity-diagram.svg)

## Seeing worked example 3
<!-- bite: a907887a-f958-4d08-99cf-e973a406a05c -->

![An activity diagram of a single-server queue: a zigzag arrival line feeds a queue drawn as a circle, which feeds a service activity drawn as a rectangle, which leads to a zigzag departure line; a small circle for the server resource is joined to the service rectangle by dashed seize and release arrows.](images/ss-activity-diagram.svg)

## Worked example 4: the same diagram for a car wash
<!-- bite: d85ccfe3-21f7-43dc-8fd3-1703193c095f -->

**Setup.** Redraw worked example 3's symbols on a one‑bay car wash: cars arrive by zigzag, wait in the queue circle, wash in the rectangle seizing the single bay circle by dashed arrows, then leave by zigzag. Same five symbols, new nouns — the diagram is checked by its symbols, not its labels.

## Seeing worked example 4
<!-- bite: 2f8f50ac-b52d-463f-bb20-38d81413eb70 -->

![An activity diagram of a one-bay car wash: a zigzag arrival line feeds the queue of waiting cars, which feeds the wash activity rectangle, which leads to a zigzag departure line; the single bay resource circle is joined to the wash rectangle by dashed seize and release arrows.](images/ss-36-carwash-activity.svg)

## Worked example 5: the pseudo-code
<!-- bite: 92645c31-ac98-46e7-ad2a-341b70f8ed02 -->

The same single-server queue, written as pseudo-code:

```text
CREATE customers with EXPO(mean inter-arrival)
PROCESS customers
    SEIZE 1 server
    DELAY for service time
    RELEASE 1 server
END PROCESS
DISPOSE customer
```

Each line becomes one Arena module, or one setting inside the PROCESS module. [[systems-simulation/39-arena-3|Lesson 39]] builds exactly this.

## Seeing worked example 5
<!-- bite: 6b8b482f-d0c0-448c-82e3-5e400a118f20 -->

![The single-server queue pseudo-code as three Arena modules: CREATE customers with exponential arrivals of mean 6 minutes, PROCESS seizing one server, delaying a NORM(5,1) service time and releasing it, then DISPOSE the customer.](images/ss-36-pseudo-map.svg)

## Common pitfalls
<!-- bite: 9e7299a6-d413-4ffa-831c-fb2bb745e4c0 -->

1. **Mixing up time-delayed and condition-delayed.** Waiting for a clock time is time-delayed; waiting for a server is condition-delayed.
2. **Building before drawing.** The activity diagram is where missing queues and resources show up.
3. **Thinking several entities move at once.** Arena moves one at a time, even at the same simulated moment.
4. **Calling a queued customer time‑delayed.** She waits for a condition (a free server), not a clock time — the distinction worked example 2 traces.
5. **Skipping the activity diagram.** Missing queues and resources surface on paper (worked example 4), not after building.
6. **Reading pseudo-code as Arena syntax.** The pseudo‑code of worked example 5 maps to modules and settings; typing it literally builds nothing.

The model is designed. Next lesson builds it in Arena step by step, sets the run parameters, and checks the result against theory.

## Limits: the calendar is exact, the model is still a sketch
<!-- bite: b05628f9-e24d-4757-bd8a-58c7b9832bf3 -->

- **One entity at a time is a modelling convention.** Simultaneous events are ordered by Arena's phases, so tie behaviour comes from the engine, not from physics.
- **Pseudo-code hides the data modules.** Worked example 5's three lines still need RESOURCE and QUEUE definitions filled in the spreadsheet ([[systems-simulation/37-arena-1|lesson 37]]).
- **Dormant entities need explicit logic.** Nothing wakes them automatically; a model that forgets the wake‑up strands entities forever.

## Check your understanding
<!-- bite: 9a1fa3bc-ca67-43e9-8268-fa03d31f2cea -->

Try each one before you open the answer.

1. <!-- q: mcq id="82d5153e" -->
   A customer is waiting in line because the only teller is busy. Which entity state is the customer in?

   - [ ] Active
   - [ ] Time-delayed
   - [x] Condition-delayed
   - [ ] Dormant

   <details><summary>Answer</summary>

   Condition-delayed: waiting for a condition, a free teller, not for a set time.

   </details>

2. <!-- q: mcq id="4dd6f311" -->
   A customer is in service and will finish at minute 42. Which state are they in?

   - [ ] Ready
   - [x] Time-delayed
   - [ ] Condition-delayed
   - [ ] Active

   <details><summary>Answer</summary>

   Time-delayed: their next event is scheduled for a known time.

   </details>

3. <!-- q: gap id="2b39b770" answers="entity movement;clock update" -->
   Arena alternates between the ___ phase, where the active entity moves until it hits a delay, and the ___ phase, where the clock jumps to the next event.

   <details><summary>Answer</summary>

   The entity movement phase, then the clock update phase.

   </details>

4. <!-- q: sketch id="fea335dd" -->
   Draw an activity diagram for a car wash with one washing bay: cars arrive, wait in line, are washed using the bay, and leave.

   <details><summary>Answer</summary>

   ![An activity diagram of a single-server queue: a zigzag arrival line feeds a queue circle, then a service rectangle, then a zigzag departure line, with a small resource circle joined to the service rectangle by dashed seize and release arrows.](images/ss-activity-diagram.svg)

   What to check:
   - a zigzag line for cars arriving, and another for cars leaving;
   - a circle for the line of waiting cars;
   - a rectangle for the washing activity;
   - a small circle for the bay, joined to the washing rectangle by dashed arrows for seizing and releasing it.

   </details>

5. <!-- q: open id="96c44f49" -->
   Write the pseudo-code for a single-server queue with exponential arrivals of mean 6 minutes and service times of NORM(5, 1) minutes.

   <details><summary>Answer</summary>

   ```text
   CREATE customers with EXPO(6)
   PROCESS customers
       SEIZE 1 server
       DELAY for NORM(5, 1)
       RELEASE 1 server
   END PROCESS
   DISPOSE customer
   ```

   </details>

## Check your understanding: worked problems
<!-- bite: c1eab6e1-8a2a-4031-aca3-bf0d418e63fd -->

Name the state, event or sketch from the case itself first.

1. <!-- q: exact id="90cf6340" answer="11" -->
   An event calendar holds events at minutes $25$, $11$ and $30$, and the clock is at $8$. To what minute does the clock jump next?

   <details><summary>Answer</summary>

   The earliest calendar event: $\min(25, 11, 30) = \mathbf{11}$ minutes — the clock update phase skips straight there, moving one entity at that moment.

   </details>

2. <!-- q: mcq id="4b8d15d2" -->
   An order entity sits idle until a special signal module wakes it to start picking. Which entity state is it in meanwhile?

   - [ ] Ready
   - [ ] Time-delayed
   - [ ] Condition-delayed
   - [x] Dormant

   <details><summary>Answer</summary>

   Dormant: it moves only when special logic wakes it, unlike time‑delayed (a scheduled clock time) or condition‑delayed (a named condition such as a free server).

   </details>

3. <!-- q: sketch id="8999c9f0" -->
   Draw an activity diagram for a service desk with one shared queue and two servers: customers arrive, wait in the one queue, are served by either server, and leave.

   <details><summary>Answer</summary>

   ![An activity diagram for a two-server desk: a zigzag arrival line feeds one queue circle, which feeds the service activity rectangle served by either of two server resource circles joined by dashed seize and release arrows, then a zigzag departure line.](images/ss-36-sketch2.svg)

   What to check:
   - one zigzag arrival line and one queue circle before the activity;
   - a service rectangle with two server circles dashed to it (seize/release);
   - a zigzag departure line after the rectangle, and no second queue.

   </details>

4. <!-- q: open id="f0cfefc7" -->
   Write the pseudo-code for a single-server queue with exponential arrivals of mean $8$ minutes and service times NORM$(5, 1)$ minutes.

   <details><summary>Answer</summary>

   ```text
   CREATE customers with EXPO(8)
   PROCESS customers
       SEIZE 1 server
       DELAY for NORM(5, 1)
       RELEASE 1 server
   END PROCESS
   DISPOSE customer
   ```

   Each line then becomes one module or one PROCESS setting, as in worked example 5.

   </details>

## Before moving on
<!-- bite: 7113013f-868e-4777-8b23-9cd5938a5878 -->

You can explain how Arena moves time, name the entity states and draw an activity diagram. **Next:** [[systems-simulation/39-arena-3|39 — Arena 3]]: building and running a single-server queue.

## Related
<!-- bite: 0c1edc03-1780-47c3-a283-a8703e0c8a4e -->

- Previous: [[systems-simulation/37-arena-1|37 — Arena 1]] — the environment, modules and functions.
- [[systems-simulation/index|Systems simulation map]]

## About this lesson
<!-- bite: ccec7379-aca6-4423-8cbf-985d39d537b5 -->

**Level:** Beginner to intermediate. **Covers:** the event calendar and the two phases, the five entity states, the run controller, the activity diagram and its pseudo-code.

**Where it sits:** part 2 of 4 on Arena.

**Source:** the author's own SSG 517 study notes, section 8. The diagram comes from `scripts/diagrams/systems_simulation.py`.

Brought to standard on 2026-12-14: a question opening line, an everyday-picture bite and numbered terms lists; five traced worked examples (the event calendar on [[systems-simulation/11-discrete-event-simulation|lesson 11]]'s bank, one customer through the five states, the activity diagram, its car‑wash redrawing, and pseudo‑code mapped to modules) each pictured from `scripts/diagrams/systems_simulation.py`; pitfalls extended from three to six, a limits bite, a Previous link in Related, and a worked-problems quiz taking the lesson from 5 to 9 questions.
