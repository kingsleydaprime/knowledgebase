---
id: 1c61a89f-b363-43aa-aef4-83a3f652fab0
---

# Animation Software

**Animation software draws a simulation's entities moving, and what matters most is how tightly it is coupled to the model's events.**

## Before you start
<!-- bite: e91d0ee5-ce7d-4a8b-b765-217625813314 -->

You should have read [[systems-simulation/44-animating-simulation-models|44 — Animating Simulation Models]] and [[systems-simulation/39-arena-3|39 — Arena 3]] for the bank model whose pictures this lesson discusses.

After this lesson you will be able to:

1. describe how animation software sits on a model: shared logic, picture layer, playback;
2. compute playback wall‑clock times at different playback speeds;
3. choose between integrated, standalone‑replay and report‑only support by how tightly each is coupled to the events.

## What animation software is
<!-- bite: aa81909a-a256-4afd-911f-0a067f584b32 -->

[[systems-simulation/44-animating-simulation-models|Lesson 44]] said why to animate. But what software does it, and how does it stay tied to the events? It comes in three couplings to the model logic. **Integrated animation** lives inside the simulator package (Arena's animated flowchart from [[systems-simulation/39-arena-3|lesson 39]] is the subject's example): the same engine that fires events also moves entity pictures, so frames cannot drift from the calendar. **Standalone animation** replays a logged list of events produced by a run elsewhere; it is faithful exactly when that log is complete. **Reports only** — charts of queue lengths and utilisations with no entity pictures at all — is statistics, not animation, however pretty the graphs. This lesson teaches those couplings honestly at paradigm level. No animation software — integrated, standalone or otherwise — is installed in this vault and none is run here; where a run is needed, a small Python check of the underlying state logic is written, run, and matched against the lesson's traces, and the lesson says so plainly each time.

## Think of it like this
<!-- bite: f3e27b1d-ad31-4ad4-945e-3c4c08a1e511 -->

Think of a satnav voice versus a printed route. The satnav is integrated: it knows the car’s real position from the same system that routes it, so its announcements cannot drift from where the car is. A friend reading your journey log aloud afterwards is standalone replay: faithful only if the log recorded every turn. A printed summary of distances travelled is a report: useful numbers, no journey pictured at all.

Animation software choices are those three relationships to the run. **Where the analogy stops working.** A satnav can be wrong about traffic while right about position, and integrated animation can picture a wrong model beautifully — coupling guarantees the pictures match the events, never that the events match reality.

## Terms used in animation software
<!-- bite: ddedf779-4f1e-40e9-bf15-294a22f10b86 -->

1. **Integrated animation:** This is animation driven by the same engine and event calendar as the model, so frames cannot drift from events.
2. **Standalone animation:** This is a separate replay driven by a logged event list, faithful only when that log is complete.
3. **Entity picture:** This is the marker drawn for an entity, positioned by state: waiting, in service, leaving.
4. **Playback speed:** This is how much simulated time passes on the screen in one second, such as $3$ simulated minutes per second. It can also be compared with real speed: $3$ minutes is $180$ seconds, so that is $180\times$.

## Terms used in animation software: control
<!-- bite: d6aaf79f-8c23-4318-80ad-ee5d270c8e6c -->

5. **Frame stepping:** This is advancing the picture event by event, the playback cousin of [[systems-simulation/33-verification-and-validation-1|lesson 33]]'s stepping.
6. **Reports only:** This is statistics and charts with no entity pictures — output analysis ([[systems-simulation/36-output-analysis|lesson 36]]), not animation.

## The software map: logic, pictures, playback
<!-- bite: 66eb25e6-6fca-45af-8713-37e019bf4d32 -->

Whatever the package, three layers are worth separating before believing any of them:

1. **Model logic** — events, states and statistics, shared by everything.
2. **Animation layer** — entity pictures tied to states: this picture sits in the queue while that state lasts.
3. **Playback** — speed controls and frame stepping over the same events; changing playback changes no event time.

Worked example 1 traces that map on the Arena bank of [[systems-simulation/39-arena-3|lesson 39]], whose CREATE/PROCESS/DISPOSE modules are the flowchart this lesson's pictures would move through.

## Worked example 1: the bank's pictures on the shared logic
<!-- bite: a181bf11-6384-44d4-b6c7-7e7c65bed50d -->

**Setup.** Take [[systems-simulation/39-arena-3|lesson 39]]'s bank (CREATE arrivals, PROCESS teller serving, DISPOSE exits) and assign each module its picture behaviour on the [[systems-simulation/11-discrete-event-simulation|lesson 11]] trace (arrivals $0$, $3$, $4$; service $5$).

1. **CREATE fires at $0$, $3$, $4$:** customer pictures appear at the entrance — customer 2's appears at $3$.
2. **PROCESS seizes at $0$ and $5$:** customer 1's picture sits at the teller $0$–$5$; customer 2's moves there at $5$, having waited in the queue picture $3$–$5$.
3. **DISPOSE fires at $5$, $10$, $15$:** pictures leave and are counted. Integrated animation cannot drift here, because the same calendar fires the pictures and the statistics.

## Seeing worked example 1
<!-- bite: 406ca0b7-766b-484b-9e6d-7cc0c610517f -->

![How animation software sits on a model, schematically: the model logic of events, states and statistics is shared, an animation layer ties entity pictures to those states, and screen playback adds speed controls and frame stepping without changing any event time.](images/ss-43-software-map.svg)

## Runnable check: picture states in Python
<!-- bite: 64cb1df6-4f19-47ce-ae4e-a1576feeefb9 -->

No animation software is installed here. Instead, the state logic every picture must obey is run in Python, and its output must match worked example 1. Save the code as `anim43_check.py` and run `python3 anim43_check.py`; the code is the next bite, its output the one after.

## Runnable check continued: the code
<!-- bite: 7beb1ee6-f070-4d8b-9afe-6767ba2fe840 -->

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
for t in (0, 3, 5, 10):
    a, start, dep = rows[1]
    state = "not arrived" if t < a else "waiting" if t < start else "in service" if t < dep else "left"
    print(f"t={t}: customer 2 picture is {state}")
```

## Runnable check continued: what it prints
<!-- bite: a52a334c-fffe-451c-ba55-ad44c763f208 -->

It prints:

```text
t=0: customer 2 picture is not arrived
t=3: customer 2 picture is waiting
t=5: customer 2 picture is in service
t=10: customer 2 picture is left
```

Those four picture states are exactly worked example 1's frames for customer 2. The check verifies the state logic; it is not animation software and claims nothing about any package's interface.

## Worked example 2: the same hour at four playback speeds
<!-- bite: 1f0e3ca0-f022-49bd-8963-7ace20f4d7eb -->

**A run covers $60$ simulated minutes. How long does it take to show at $5$ simulated minutes per second?**

**What we know:** simulated time $= 60$ minutes, playback speed $= 5$ simulated minutes per second. **What we want:** showing time $= ?$

$$\begin{aligned}
\text{Showing time} &= \frac{\text{simulated time}}{\text{playback speed}} &&\text{put the values in} \\
&= \frac{60}{5} &&\text{divide} \\
&= \mathbf{12 \text{ seconds}}
\end{aligned}$$

And how many times real speed is that? At real speed, $1$ simulated second takes $1$ second to show, so change the minutes to seconds:

$$\begin{aligned}
\text{Times real speed} &= \text{simulated minutes per second} \times 60 &&\text{put the value in} \\
&= 5 \times 60 &&\text{multiply} \\
&= \mathbf{300\times}
\end{aligned}$$

## Worked example 2 continued: twelve seconds of lunchtime
<!-- bite: 048d2ce5-ed80-4737-a5f3-7a9bb8d0e366 -->

The other speeds are worked in the same way:

| Playback speed (simulated minutes per second) | Times real speed | Showing time for $60$ minutes |
| :-: | :-: | :-: |
| $0.5$ | $30\times$ | $120$ seconds |
| $1$ | $60\times$ | $60$ seconds |
| $3$ | $180\times$ | $20$ seconds |
| $5$ | $300\times$ | $12$ seconds |

All four are much faster than real life. At **real speed**, $60$ simulated minutes take $60$ minutes to show.

A manager who watches the lunchtime rush at $5$ simulated minutes per second sees $12$ seconds of a queue that held customers for real minutes. State the speed, or the playback has edited the evidence.

## Seeing worked example 2
<!-- bite: e3452b15-552a-405d-ab0f-982c4d16c302 -->

![Wall-clock seconds needed to play a 60 simulation-minute run at four playback speeds: 120 seconds at half a simulated minute per second, 60 at 1, 20 at 3, and 12 at 5 simulated minutes per second.](images/ss-43-speed-controls.svg)

## Worked example 3: integrated, standalone, or reports only?
<!-- bite: e55c1263-d037-44e4-9dfc-38685523ac6c -->

**Setup.** Choose animation support for three jobs, by coupling first.

1. **Live verification of a bank model being built ([[systems-simulation/39-arena-3|lesson 39]]):** integrated animation, driven by the same calendar — frames cannot drift from the events being debugged.
2. **A client with no simulator licence reviews last week's run:** standalone replay of the logged events, acceptable only because the log carries every arrival, seizure and release with its time.
3. **A staffing decision needing intervals, not pictures:** reports only ([[systems-simulation/36-output-analysis|lesson 36]]) — no entity pictures are wanted or honest at that job.

## Seeing worked example 3
<!-- bite: a145dfb7-5819-4d60-b3d6-f291dffdacba -->

![Choosing animation support by how tightly it is coupled: integrated animation driven by the same engine cannot drift from the events, standalone animation replaying a logged event list is faithful only if that log is complete, and charts with reports alone offer no entity pictures at all.](images/ss-43-choice-flow.svg)

## Common pitfalls
<!-- bite: cb578556-c5cb-4ba8-9e31-c3d81b484ab0 -->

1. **Claiming a package run that never happened.** No animation software is installed in this vault; the honest checks are the labelled Python state logic and the formula comparisons.
2. **Confusing playback speed with simulation speed.** Worked example 2's $5$ simulated minutes per second changes no event time; forgetting the speed misreads every wait.
3. **Trusting standalone replay with a partial log.** A lost arrival in the log is a customer who never appears on screen, however smooth the replay.
4. **Calling charts animation.** Reports‑only output (worked example 3) has no entity pictures and cannot show a frame‑by‑frame verification catch.
5. **Letting pictures drift from states.** Integrated coupling prevents drift by construction; any manual picture move must be re‑checked against the calendar ([[systems-simulation/44-animating-simulation-models|lesson 44]]).
6. **Inventing package features.** This lesson teaches couplings, pictures and speeds at paradigm level and claims no menu, format or version detail for any named product.

## Limits: software choice is not model truth
<!-- bite: f9100e96-4276-4575-bde5-64591ce15be5 -->

- **No animation software is run in this lesson.** Integrated, standalone and report‑only are taught as couplings, with Python state checks instead of any package's renderer.
- **Coupling guarantees consistency, not correctness.** Integrated frames match the events by construction (worked example 1); whether those events match reality is validation's job ([[systems-simulation/33-verification-and-validation-1|lesson 33]]–[[systems-simulation/35-verification-and-validation-3|lesson 35]]).
- **Playback is presentation.** The playback speed (worked example 2) must travel with any shown animation, or the audience's judgement is edited by the player.

## Check your understanding
<!-- bite: b30f3758-6776-42db-86be-88d02e26a8cf -->

Try each one before you open the answer.

1. <!-- q: mcq id="01f46e6b" -->
   An animation is driven by the same engine, calendar and statistics as the model itself. Which coupling is it, and what does that guarantee?

   - [ ] Standalone replay; the pictures are independent films
   - [x] Integrated animation; frames cannot drift from the events that fired them
   - [ ] Reports only; no pictures exist
   - [ ] Playback at real speed always

   <details><summary>Answer</summary>

   Integrated: one shared logic drives pictures and statistics alike (worked example 1), so a frame disagreement like [[systems-simulation/44-animating-simulation-models|lesson 44]]'s is a logic error, never a rendering drift.

   </details>

2. <!-- q: exact id="bacf9a46" answer="20" -->
   A $60$‑simulation‑minute run is played at $3$ simulated minutes per second. How many wall‑clock seconds does it take?

   <details><summary>Answer</summary>

   **What we know:** simulated time $= 60$ minutes, playback speed $= 3$ simulated minutes per second. **What we want:** showing time $= ?$

   $$\begin{aligned}
   \text{Showing time} &= \frac{\text{simulated time}}{\text{playback speed}} &&\text{put the values in} \\
   &= \frac{60}{3} &&\text{divide} \\
   &= \mathbf{20 \text{ seconds}}
   \end{aligned}$$

   </details>

3. <!-- q: exact id="c5fa3215" answer="waiting" accept="waiting in queue|in queue" -->
   In the runnable check's trace (arrivals $0$, $3$, $4$; service $5$), what does customer 2's picture show at $t = 3$?

   <details><summary>Answer</summary>

   Waiting: it arrives at $3$ while the teller is busy until $5$, and the program prints `t=3: customer 2 picture is waiting`.

   </details>

4. <!-- q: gap id="d65fd9de" answers="integrated" -->
   Animation driven by the same event engine as the model, so its frames cannot drift from the events, is called ___ animation.

   <details><summary>Answer</summary>

   Integrated animation — worked example 3's first choice for live verification during building.

   </details>

5. <!-- q: open id="e42e8bbd" -->
   A report says "the model was animated in its simulation package and verified frame by frame". This vault has installed no animation package and run none. Rewrite the claim honestly in one sentence, naming what was actually done here.

   <details><summary>Answer</summary>

   No animation package was run: schematic frames were generated from the asserted event trace ([[systems-simulation/44-animating-simulation-models|lesson 44]]) and the picture‑state logic was checked with a runnable Python hand‑simulation whose printed states match those frames.

   </details>

## Check your understanding: worked problems
<!-- bite: 8635bc8b-6bd5-4717-a1f4-9ad560a39918 -->

Speeds and states first, on each calculable one.

1. <!-- q: exact id="7fde1639" answer="12" -->
   A $60$‑simulation‑minute run is played at $5$ simulated minutes per second. How many wall‑clock seconds does it take?

   <details><summary>Answer</summary>

   **What we know:** simulated time $= 60$ minutes, playback speed $= 5$ simulated minutes per second. **What we want:** showing time $= ?$

   $$\begin{aligned}
   \text{Showing time} &= \frac{\text{simulated time}}{\text{playback speed}} &&\text{put the values in} \\
   &= \frac{60}{5} &&\text{divide} \\
   &= \mathbf{12 \text{ seconds}}
   \end{aligned}$$

   </details>

2. <!-- q: exact id="14e24eed" answer="120" -->
   A $60$‑simulation‑minute run is replayed more slowly, at $0.5$ simulated minutes per second. How many wall‑clock seconds does it take?

   <details><summary>Answer</summary>

   **What we know:** simulated time $= 60$ minutes, playback speed $= 0.5$ simulated minutes per second. **What we want:** showing time $= ?$

   $$\begin{aligned}
   \text{Showing time} &= \frac{\text{simulated time}}{\text{playback speed}} &&\text{put the values in} \\
   &= \frac{60}{0.5} &&\text{divide} \\
   &= \mathbf{120 \text{ seconds}}
   \end{aligned}$$

   This is slower than the others, but it is still $30\times$ real speed.

   </details>

3. <!-- q: mcq id="5b048785" -->
   A standalone animation replay shows $180$ customers, but the run's own statistics counted $200$ arrivals. What is the likely fault?

   - [ ] Playback was too fast
   - [x] The logged event list fed to the replay is incomplete, so $20$ arrivals never appear on screen
   - [ ] The sink block was missing
   - [ ] The replay ran at $5$ simulated minutes per second

   <details><summary>Answer</summary>

   Standalone replay is faithful only when its log is complete (worked example 3): $20$ missing arrivals in the log become $20$ customers the replay cannot show, whatever its speed.

   </details>

4. <!-- q: open id="01667263" -->
   For each job — (a) debugging a model while building it in its own package, (b) showing last week's run to a client with no licence, (c) deciding staffing from intervals — name the animation support you would choose and why.

   <details><summary>Answer</summary>

   (a) Integrated animation: driven by the same calendar being debugged, so frames cannot drift from the logic under test. (b) Standalone replay of the complete event log, checked against the run's arrival count before showing. (c) Reports only: staffing needs replicated means with half‑widths ([[systems-simulation/36-output-analysis|lesson 36]]), which pictures cannot supply.

   </details>

## Practice — independent task
<!-- bite: c55378ca-55ba-4477-893c-4af0586592bd -->

Paper‑trace first, then run the check, on new numbers: one server, arrivals at $0$, $2$, $7$ minutes, services $3$, $3$, $2$ minutes, in arrival order.

1. By hand: write each entity's picture state at $t = 0$, $2$, $3$, $6$, $9$ (waiting / in service / left / not arrived).
2. In Python: reuse the runnable check's logic with these lists and sample times, printing each state.

**Done when** hand trace and program agree at every sampled time — in particular entity 2 is waiting at $t = 2$, in service at $t = 3$, and left by $t = 6$ — and you can state the playback speed you would quote beside any animation of this run.

## Before moving on
<!-- bite: 641ef384-1bfd-4eeb-8bb0-0be67408b93b -->

You can place animation software by its coupling to the model, compute playback times, and say plainly that no package was run. **Next:** [[systems-simulation/46-proof-animation|46 — Proof Animation]]: animating a simulation in Proof Animation, at the same honest paradigm level.

## Related
<!-- bite: 122e2530-6432-45d2-8aac-a46727e4f388 -->

- Previous: [[systems-simulation/44-animating-simulation-models|44 — Animating Simulation Models]] — why and how a simulation is animated.
- [[systems-simulation/39-arena-3|39 — Arena 3]] — the bank model whose modules Worked example 1 pictures.
- [[systems-simulation/index|Systems simulation map]]

## About this lesson
<!-- bite: a51f762f-00a4-4695-a910-5d229694573a -->

Planned from the SSG 529 course outline in the [[old-unilag-systems-engineering/index|Old UNILAG Systems Engineering]] course guide.

Brought to standard on 2026-12-14: written in full from the stub — animation software taught by coupling (integrated, standalone replay, reports‑only) on the Arena bank of [[systems-simulation/39-arena-3|lesson 39]] and the lesson‑09 trace, playback speeds computed for a 60‑minute run, and a tool‑choice trace, each pictured from `scripts/diagrams/systems_simulation.py` as labelled schematics. No animation software is installed or run anywhere in the lesson; the runnable Python check of picture states was executed and its output reproduced verbatim. Stub `id` and About bite preserved verbatim; quizzes $9$ questions with a worked‑problems set; pitfalls $6$; Practice with a Done‑when trace.
