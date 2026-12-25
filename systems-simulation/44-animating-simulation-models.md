---
id: 83b58b52-1e12-41ca-ac00-1bd78580ee5a
---

# Animating Simulation Models

**Animating a simulation model means attaching pictures to entities and locations so that each picture moves through the states the events dictate.**

## Before you start
<!-- bite: 60604356-1c17-4463-b4c9-f7531cb011e3 -->

You should have read [[systems-simulation/43-extend|43 — Extend]] and [[systems-simulation/11-discrete-event-simulation|11 — Discrete-Event Simulation]] for the event calendar every frame below is tied to.

After this lesson you will be able to:

1. say what animation is for in verification and in communication, with an example of each;
2. read a schematic animation frame against the event trace and spot a picture that disagrees;
3. compute the playback speed distortion between simulation time and wall‑clock time.

## What animating a simulation model is
<!-- bite: de9d9b78-4ce4-467a-a560-045e52c2592c -->

[[systems-simulation/41-slx|Lesson 41]] to [[systems-simulation/43-extend|lesson 43]] built models in three tools. But why animate a model at all, when the numbers are already there? As the event calendar fires, each picture walks through arriving, waiting, in service and leaving. Nothing in the animation computes anything new — the same events drive the statistics and the pictures — which is exactly its two uses: **verification** ([[systems-simulation/33-verification-and-validation-1|lesson 33]]: watch the logic walk and catch a picture or a rule that disagrees with the design) and **communication** ([[systems-simulation/10-the-simulation-study-2|lesson 10]]'s ticked challenge: show a manager the queue forming instead of arguing over a mean). This lesson teaches that paradigm on this subject's own bank numbers. No animation software is installed in this vault and none is run here; every picture below is a schematic trace generated from the asserted event numbers, labelled as such, and the underlying logic is checked with a runnable Python hand‑simulation whose output is reproduced verbatim.

## Think of it like this
<!-- bite: 654c7859-866a-4789-a3c9-529d7575b152 -->

Think of a replay in a football broadcast. The referee's notebook holds the match events — goal at minute 12, foul at 30 — and the replay shows the same events again as pictures, slowed at the controversial moment so everyone can see whether the striker was offside. The replay decides nothing new; it lets eyes verify what the notebook recorded.

Animation is the replay for a simulation run: events are the notebook, pictures are the replay. **Where the analogy stops working.** A broadcast replay is slowed uniformly for drama, while simulation playback speed is a free distortion — a $15$‑minute bank day can pass in $3$ wall‑clock seconds — so a viewer must never read wall‑clock feelings as simulation facts (worked example 2).

## Terms used in animating simulation models
<!-- bite: 6c58a9af-4858-494d-bb1b-c2baa265305d -->

1. **Animation:** This is the pictorial run of a model, entity pictures moving through states as events fire.
2. **Entity picture:** This is the marker drawn for an entity, shown in a waiting position, at a server, or leaving, by state.
3. **Frame:** This is the picture at one simulation instant, tied to the event just fired — frames below are schematic traces, not screenshots.
4. **Animation speed:** This is playback wall‑clock time per simulation time, such as $5\times$ when $15$ simulation minutes pass in $3$ wall seconds.

## Terms used in animating simulation models: uses
<!-- bite: 5750cda6-d296-4180-85c6-b2e55cd0f8ac -->

5. **Verification by animation:** This is watching the run to catch logic or picture errors against the design, [[systems-simulation/33-verification-and-validation-1|lesson 33]]'s animation technique.
6. **Communication:** This is showing stakeholders the behaviour — a queue forming, a bottleneck filling — that statistics alone struggle to convey.

## Why animate: two jobs, one set of events
<!-- bite: ff54a300-d9ee-469c-9d69-e4c4f8730a5f -->

1. **Verification (built right?):** step through the run and watch one entity walk its path. A customer shown in service while the teller is busy elsewhere (worked example 3) is a picture logic error found by eye, faster than by reading a report.
2. **Communication (right model, believed?):** a manager who will not read a confidence interval ([[systems-simulation/36-output-analysis|lesson 36]]) will watch a queue grow at lunchtime and understand the staffing question. Face validity ([[systems-simulation/34-verification-and-validation-2|lesson 34]]) is built frame by frame.
3. **What animation is not:** evidence by itself. A smooth, plausible run can still carry wrong distributions and wrong assumptions; the statistics and formula checks of [[systems-simulation/34-verification-and-validation-2|lesson 34]]–[[systems-simulation/36-output-analysis|lesson 36]] remain the verdict.

## Worked example 1: four frames of the bank
<!-- bite: b077e142-fff6-4f6a-a077-070e6e6e57ba -->

**Formula.** Frames are read off the event trace: start $= \max(\text{arrival}, \text{previous departure})$, departure $=$ start $+$ service.

**Knowns:** [[systems-simulation/11-discrete-event-simulation|lesson 11]]'s bank — arrivals $0$, $3$, $4$, service $5$ each. **Want:** who is pictured where at $t = 0$, $3$, $5$, $10 \; = ?$

## Worked example 1 continued: reading the frames
<!-- bite: b734828e-d3a7-4cb7-b45d-c8f8428e4cc7 -->

**Put in the values:** departures are $5$, $10$, $15$ with waits $0$, $2$, $6$.

1. **$t = 0$:** customer 1's picture at the teller (in service).
2. **$t = 3$:** customer 2's picture enters the queue, customer 1 still at the teller.
3. **$t = 5$:** customer 1 leaves; customer 2's picture moves to the teller, customer 3 (arrived $4$) waits.
4. **$t = 10$:** customer 2 leaves; customer 3 is served.

Every frame change sits on a calendar event ($0$, $3$, $5$, $10$). There is no frame at $t = 7$, because nothing happened then — animation updates at events, however smoothly they are interpolated between.

## Seeing worked example 1
<!-- bite: cb1ea72d-90ba-475e-a564-c0f0161778a4 -->

![Four schematic animation frames for the bank of lesson 11, labelled schematic traces and not screenshots: at t 0 customer 1 is at the teller, at t 3 customer 2 enters the queue, at t 5 customer 1 leaves and customer 2 is served, and at t 10 customer 2 leaves and customer 3 is served.](images/ss-42-anim-frames.svg)

## Runnable check: customer 2's states in Python
<!-- bite: e356f40e-e5e9-43ba-a960-646798f4e13e -->

No animation software is installed here. Instead, the underlying state logic is run in Python, and its output must match the frames above. Save the code as `anim42_check.py` and run `python3 anim42_check.py`; the code is the next bite, its output the one after.

## Runnable check continued: the code
<!-- bite: f1fa0195-3bfd-4038-a0d6-b9d9b7f08f78 -->

```python
def hand_sim(arrivals, services):
    rows, free_at = [], None
    for a, s in zip(arrivals, services):
        start = a if free_at is None else max(a, free_at)
        dep = start + s
        rows.append((a, start, dep))
        free_at = dep
    return rows

rows = hand_sim([0, 3, 4], [5, 5, 5])
for t in (0, 2, 4, 6, 10, 12):
    a, start, dep = rows[1]
    state = "not arrived" if t < a else "waiting" if t < start else "in service" if t < dep else "left"
    print(f"t={t}: customer 2 is {state}")
```

## Runnable check continued: what it prints
<!-- bite: 173998a3-77a4-4534-8b4f-f3e4aaf326f8 -->

It prints:

```text
t=0: customer 2 is not arrived
t=2: customer 2 is not arrived
t=4: customer 2 is waiting
t=6: customer 2 is in service
t=10: customer 2 is left
t=12: customer 2 is left
```

Customer 2 is waiting at $t = 4$ and gone by $t = 10$, exactly as the frames show. The check verifies the state logic every picture must obey; it is not an animation and claims nothing about any animation software.

## Worked example 2: how fast is the replay?
<!-- bite: 7ac06843-bd43-40c9-a066-15cc9e93ad94 -->

**Formula.** Playback speed $=$ simulation time shown $/$ wall‑clock time taken.

**Knowns:** the $15$‑minute bank trace is shown in $3$ wall‑clock seconds. **Want:** the speed factor, and the wall time for the $5$‑minute service segment $=?$

## Worked example 2 continued: five times too fast to feel
<!-- bite: 70fa049d-141e-4ebf-9b12-2a7b9a2e43b5 -->

**Put in the values:** speed $= 15/3 = \mathbf{5\times}$ simulation speed. Each simulation minute occupies $3/15 = 0.2$ wall seconds, so customer 2's $2$‑minute wait flashes past in $0.4$ wall seconds — invisible to a viewer judging patience by feel. Slow‑motion replay of just that segment stretched over $2$ wall seconds runs at $2.5\times$ and makes the wait visible. Always state the speed beside any animated claim, or the replay lies by pacing.

## Seeing worked example 2
<!-- bite: a934b04b-df6e-4ff7-89b0-ca69dd3b7b87 -->

![Animation speed against simulation speed for the 15 minute bank trace shown in 3 wall-clock seconds: the playback runs 5 times simulation speed, so each simulation minute takes 0.2 wall seconds and a slow-motion replay of the 5 minute service segment would stretch it.](images/ss-42-speed-scale.svg)

## Worked example 3: the frame that disagrees
<!-- bite: 96e2fb30-6e8d-48ef-bd04-360387026116 -->

**Setup.** A trainee's animation shows customer 2 already in service at $t = 3$. The event trace says the teller is busy with customer 1 until minute $5$.

1. **Compare picture with calendar:** at $t = 3$ the trace has customer 2 waiting (arrived, teller busy), never in service.
2. **Verdict:** the picture logic is wrong — it moves entities to the server on arrival instead of on seizure. This is a verification catch ([[systems-simulation/33-verification-and-validation-1|lesson 33]]): fix the animation's state rule, then re‑watch; the queue statistics were computed from the same wrong move may also be affected, so re‑check them too.
3. **Moral:** animation found in seconds what a report table hides — which is its verification job, done honestly.

## Seeing worked example 3
<!-- bite: ff756750-a628-45d2-b2e0-d3946c5e0f1f -->

![Catching a verification error by animation: a frame showing customer 2 in service at minute 3 disagrees with the event trace, where the teller is busy until minute 5 and customer 2 is waiting, so the picture logic, not the queue arithmetic, is what must be fixed.](images/ss-42-verify-catch.svg)

## Common pitfalls
<!-- bite: 38e76e77-9fca-4631-a9f7-eb52e2cd9f93 -->

1. **Claiming a rendered animation that never happened.** No animation software is installed here; every picture in this lesson is a labelled schematic trace from the asserted event numbers.
2. **Reading wall‑clock feelings as simulation facts.** At $5\times$ speed (worked example 2) waits vanish; always state the playback factor.
3. **Trusting a smooth run as validation.** Plausible motion can carry wrong distributions; [[systems-simulation/34-verification-and-validation-2|lesson 34]]–[[systems-simulation/36-output-analysis|lesson 36]]'s checks decide correctness, not the replay.
4. **Interpolating states between events.** Frames change at events (worked example 1); an entity gliding slowly to the teller invents a state the calendar never scheduled.
5. **Animating before verifying the logic.** Worked example 3's wrong frame came from picture logic written before it was checked against the trace.
6. **Showing one run to managers as the answer.** One animated replication is one random sample ([[systems-simulation/36-output-analysis|lesson 36]]); pair the picture with its interval.

## Limits: pictures persuade, numbers decide
<!-- bite: 0e02f124-701f-4d38-9517-3f5c6ede7009 -->

- **No animation software is run in this lesson.** The frames are schematic traces generated from the event numbers by the diagram script; the runnable check is Python state logic, labelled as such.
- **Speed distorts judgement.** Playback compresses waits and stretches nothing honestly unless the factor is stated (worked example 2).
- **Animation inherits the model's errors.** A wrong service distribution animates just as smoothly as a right one; formula and data checks ([[systems-simulation/34-verification-and-validation-2|lesson 34]]–[[systems-simulation/36-output-analysis|lesson 36]]) are the arbiters.

## Check your understanding
<!-- bite: c6a34fbc-597f-4b3f-a96c-8f77dcd93866 -->

Try each one before you open the answer.

1. <!-- q: mcq id="365d544d" -->
   In [[systems-simulation/33-verification-and-validation-1|lesson 33]]'s verification techniques, what job does checking the animation do?

   - [ ] It replaces the statistics with a prettier report
   - [x] It lets the modeller watch entities walk the design and catch picture or logic errors against the specification
   - [ ] It proves the model matches the real system
   - [ ] It removes the need for breakpoints

   <details><summary>Answer</summary>

   Watching the animation is a verification technique: the frames must imitate the design, and worked example 3 is exactly such a catch. Matching reality is validation's separate job.

   </details>

2. <!-- q: exact id="5ad8dd6c" answer="5" -->
   A $15$‑simulation‑minute bank day is shown in $3$ wall‑clock seconds. What is the playback speed factor?

   <details><summary>Answer</summary>

   Formula: speed $= 15/3 = \mathbf{5\times}$ simulation speed — each simulation minute takes $0.2$ wall seconds (worked example 2).

   </details>

3. <!-- q: exact id="b23ab2ee" answer="waiting" accept="waiting in queue|in queue" -->
   In the bank trace (arrivals $0$, $3$, $4$; service $5$ each), customer 2 is pictured at simulation minute $4$. What state is the picture in?

   <details><summary>Answer</summary>

   Waiting: customer 2 arrived at $3$ and the teller is busy until $5$, so at minute $4$ the frame must show it in the queue — the runnable check prints exactly this at $t = 4$.

   </details>

4. <!-- q: gap id="52676638" answers="verification;communication" -->
   Animation serves ___ when it catches a frame disagreeing with the design, and ___ when it shows a manager a queue forming.

   <details><summary>Answer</summary>

   Verification, then communication: the same pictures working the two jobs of [[systems-simulation/33-verification-and-validation-1|lesson 33]] and [[systems-simulation/10-the-simulation-study-2|lesson 10]].

   </details>

5. <!-- q: open id="b5bbc57c" -->
   A manager watches one fast animation in which waits look trivial and concludes staffing is fine. Name two distinct things wrong with that conclusion.

   <details><summary>Answer</summary>

   First, speed: at $5\times$ playback a $2$‑minute wait lasts $0.4$ wall seconds, so felt patience is the playback factor talking, not the system (worked example 2). Second, one run is one random sample: the run shown may be a lucky day, and [[systems-simulation/36-output-analysis|lesson 36]] requires replications with intervals before any staffing conclusion. The animation also says nothing by itself about whether its distributions match reality.

   </details>

## Check your understanding: worked problems
<!-- bite: 23df5edd-569e-4caa-9393-f72b700370a0 -->

Trace first, then type the answer, on each calculable one.

1. <!-- q: exact id="85244228" answer="3" accept="3x|3×" -->
   A $60$‑simulation‑minute run is played back in $20$ wall‑clock seconds. What is the playback speed factor?

   <details><summary>Answer</summary>

   Formula: speed $= 60/20 = \mathbf{3\times}$ — each simulation minute gets one third of a wall second.

   </details>

2. <!-- q: exact id="6690171b" answer="11" -->
   One server, in arrival order: arrivals at $1$, $2$, $9$ minutes with services $4$, $4$, $2$ minutes (the Practice numbers are different; trace these). At what minute does the third entity leave?

   <details><summary>Answer</summary>

   Entity 1: $1$ to $5$. Entity 2: starts $\max(2, 5) = 5$, leaves $9$. Entity 3: arrives at $9$ exactly as entity 2 leaves, starts $9$, leaves $9 + 2 = \mathbf{11}$.

   </details>

3. <!-- q: sketch id="7903f1d1" -->
   Draw four schematic frames (labelled as traces, not screenshots) for the bank arrivals $0$, $3$, $4$ with service $5$: at $t = 0$, $3$, $5$, $10$ show which customer pictures are present and where.

   <details><summary>Answer</summary>

   ![Four schematic animation frames for the bank of lesson 11, labelled schematic traces and not screenshots: at t 0 customer 1 is at the teller, at t 3 customer 2 enters the queue, at t 5 customer 1 leaves and customer 2 is served, and at t 10 customer 2 leaves and customer 3 is served.](images/ss-42-anim-frames.svg)

   What to check:
   - frame $t = 0$: only customer 1, at the teller;
   - frame $t = 3$: customers 1 (teller) and 2 (queue);
   - frame $t = 5$: customers 2 (teller) and 3 (queue), customer 1 gone;
   - frame $t = 10$: only customer 3, at the teller.

   </details>

4. <!-- q: open id="33148ed7" -->
   An animation software claim in a report says the bank was "rendered and verified in the animation package". This vault has no such package installed. Rewrite the claim honestly in one sentence, naming what was actually produced here.

   <details><summary>Answer</summary>

   No animation software was run: schematic frames were generated from the asserted event trace (departures $5$, $10$, $15$) and the underlying state logic was checked with a runnable Python hand‑simulation whose printed output matches the frames.

   </details>

## Practice — independent task
<!-- bite: 4ba390d3-d905-468e-990e-d14bf9ac2b94 -->

Paper‑trace first, then run the check, on new numbers: one server, arrivals at $0$, $2$, $7$ minutes, services $3$, $3$, $2$ minutes, in arrival order.

1. By hand: write each entity's arrival, service start and departure, marking the calendar jumps.
2. In Python: reuse the runnable check's `hand_sim` with these lists and print departures.
3. Sketch four schematic frames at the event times, labelled as traces.

**Done when** hand trace, program and frames all agree on departures $3$, $6$, $9$ minutes (waits $0$, $1$, $0$), and your frames show entity 2 waiting at minute $2$ and gone by minute $7$.

## Before moving on
<!-- bite: 5f134bd7-e8ff-4b18-b4ed-9e37daa06f13 -->

You can read animation frames against the event trace, state the playback distortion, and say plainly that no animation software was run. **Next:** [[systems-simulation/45-animation-software|45 — Animation Software]]: the software side of animating a model, honestly scoped.

## Related
<!-- bite: 29101d27-fa87-405f-8ccb-390b4d3fec09 -->

- Previous: [[systems-simulation/43-extend|43 — Extend]] — blocks and hierarchy for the same bank.
- [[systems-simulation/11-discrete-event-simulation|11 — Discrete-Event Simulation]] — the calendar every frame is tied to.
- [[systems-simulation/index|Systems simulation map]]

## About this lesson
<!-- bite: bbb61381-9e6f-4aa3-ac27-a27328d24972 -->

Planned from the SSG 529 course outline in the [[old-unilag-systems-engineering/index|Old UNILAG Systems Engineering]] course guide.

Brought to standard on 2026-12-14: written in full from the stub — animation's verification and communication jobs taught on [[systems-simulation/11-discrete-event-simulation|lesson 11]]'s bank trace (frames at $t = 0, 3, 5, 10$), playback‑speed distortion computed ($15$ simulation minutes in $3$ wall seconds $= 5\times$), and a wrong‑frame verification catch, each pictured from `scripts/diagrams/systems_simulation.py` as labelled schematic traces. No animation software is installed or run anywhere in the lesson; the runnable Python check of customer 2's states was executed and its output reproduced verbatim. Stub `id` and About bite preserved verbatim; quizzes $9$ questions with a worked‑problems set including a sketch; pitfalls $6$; Practice with a Done‑when trace.
