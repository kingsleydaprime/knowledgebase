---
id: b488b50b-f013-4639-a58c-132446715e4d
---

# Observers

Lesson 55 needed every state, but real sensors give you only a few numbers — how do you estimate the states you cannot measure?

## Before you start
<!-- bite: 553073c8-aa07-41e1-a1e2-5fd8f1b42797 -->

You should have read [[control-theory/55-pole-placement|55 — Pole Placement]], and know what observability means ([[control-theory/54-controllability-and-observability|54 — Controllability and Observability]]).

After this lesson you will be able to:

1. explain why simply simulating the plant isn't enough, and what the innovation is;
2. derive the observer's error dynamics, $\dot{\mathbf{e}} = (A - LC)\mathbf{e}$;
3. choose an observer gain $L$ by placing the observer's poles;
4. state the separation principle and its two limits.

## What an observer is
<!-- bite: 44f117ec-5453-4e77-bdda-578ab233cf49 -->

Lesson 55 ended with a catch: state feedback $\mathbf{u} = -K\mathbf{x}$ needs every state, but you only measure $\mathbf{y} = C\mathbf{x}$, fewer numbers than states. The active suspension needs position *and* speed, and suppose it only has a position sensor.

The idea: **build a copy of the model in software, run it alongside the real system, and keep nudging it back towards reality using the measurements.** The copy's states are your estimate $\hat{\mathbf{x}}$ (read "x-hat"), and you feed the estimate to the controller.

## Think of it like this
<!-- bite: d58e2f33-f788-45ba-8431-d800ce3032dc -->

You're following a friend's car through a city, but you keep losing sight of it behind buses. Between glimpses, you guess where it is from its speed and the road. Each time you glimpse it, you correct your guess, a lot if you were way off, a little if you were close. You always have a best guess, even when you can't see it.

**Where the analogy stops working.** You'd forget your guess once you see the car again. An observer never throws its estimate away; it blends each measurement in by a fixed amount, set by the gain $L$, and that amount is the design choice.

## Terms used in observers
<!-- bite: 539ed95b-60f5-4d6e-bb99-7566374a9218 -->

1. **Observer**: This is also known as a **state observer**. It is a software copy of the plant, corrected by measurements, whose states estimate the real ones.
2. **Innovation**: This is $\mathbf{y} - C\hat{\mathbf{x}}$, the gap between the measurement and what the estimate predicted. It drives the correction.
3. **Estimation error**: This is $\mathbf{e} = \mathbf{x} - \hat{\mathbf{x}}$. Its dynamics $\dot{\mathbf{e}} = (A - LC)\mathbf{e}$ are what the gain $L$ designs.
4. **Observer gain $L$**: This is the correction gain matrix. Placing the poles of $A - LC$ is the dual of pole placement.
5. **Separation principle**: This is the result that controller and observer poles simply union. It holds for the exact linear model and says nothing about margins.
## Why just simulating fails
<!-- bite: b522e1b0-5375-4923-b9e6-3afa3a7fdb0f -->

The naive version runs the model with the same input:

$$\dot{\hat{\mathbf{x}}} = A\hat{\mathbf{x}} + B\mathbf{u}$$

This doesn't work. If the starting estimate is wrong, the error never shrinks faster than the plant's own natural decay, and if $A$ is unstable the estimate drifts away from reality exponentially. It's open-loop estimation, with all the failings of open-loop control from lesson 01.

## The Luenberger observer
<!-- bite: 1a84c3f2-6ad4-4916-aab6-f09516a5c10a -->

The fix is the same as always: **feedback, applied to the estimator.**

$$\dot{\hat{\mathbf{x}}} = A\hat{\mathbf{x}} + B\mathbf{u} + L\underbrace{(\mathbf{y} - C\hat{\mathbf{x}})}_{\text{innovation}}$$

The **innovation** $\mathbf{y} - C\hat{\mathbf{x}}$ is the gap between what you measured and what your estimate says you *should* have measured. If it's not zero, the estimate is wrong, and the gain $L$ decides how hard to correct.

![The observer: the input drives both the real plant and a software model; the plant's measured output minus the model's predicted output is the innovation, which is multiplied by the gain L and fed back into the model.](images/ct-observer.svg)

## Error dynamics
<!-- bite: db4bddb6-ea7e-4409-a474-5cb1c35db10b -->

Call the estimation error $\mathbf{e} = \mathbf{x} - \hat{\mathbf{x}}$. Subtract the observer's equation from the plant's: the $B\mathbf{u}$ terms cancel, and $\mathbf{y} - C\hat{\mathbf{x}} = C\mathbf{e}$, leaving

$$\dot{\mathbf{e}} = (A - LC)\mathbf{e}$$

In words: **the error has its own dynamics, set by $A - LC$, and they don't depend on the input at all.** So:

$$\boxed{\text{Choose } L \text{ so that } A - LC \text{ is stable} \implies \hat{\mathbf{x}} \to \mathbf{x}}$$

And by duality (lesson 54): **if $(A, C)$ is observable, you can put the eigenvalues of $A - LC$ anywhere.** It's the same pole-placement algorithm, run on $(A^T, C^T)$.

How fast? Rule of thumb: **observer poles 2 to 5 times faster than the controller poles**, so the estimate is ready before the controller needs it. Faster than that and the observer amplifies measurement noise, the trade-off the Kalman filter (lesson 57) settles optimally.

## An observer for the suspension
<!-- bite: fec1d1bc-0446-491a-abb5-b26ed961551f -->

The suspension measures position only: $C = \begin{bmatrix}1 & 0\end{bmatrix}$. With $L = \begin{bmatrix}l_1 \\ l_2\end{bmatrix}$:

$$A - LC = \begin{bmatrix}-l_1 & 1 \\ -64 - l_2 & -8\end{bmatrix}$$

Its characteristic polynomial is $s^2 + (8 + l_1)s + (64 + 8l_1 + l_2)$. The controller poles were $-8 \pm 8j$; put the observer's three times further out, at $-24 \pm 24j$, which is $s^2 + 48s + 1152$. Predict $L$ before reading on.

Matching: $8 + l_1 = 48$ gives $l_1 = 40$; $64 + 320 + l_2 = 1152$ gives $l_2 = 768$.

## Watching the observer catch up
<!-- bite: d7361c90-359a-4c36-a8a1-9e8e2545d111 -->

Release the suspension from 5 cm down, while the observer starts out believing the body is at rest at zero. It only sees position, so at first its speed estimate swings the wrong way, but within about a fifth of a second it has locked on to the true speed.

![The suspension's true speed after release from 5 centimetres down, and the observer's estimate of it starting from zero: the estimate first swings the wrong way to minus 0.47 metres per second, then matches the true speed to within 0.01 metres per second from about 0.21 seconds onwards.](images/ct-observer-catchup.svg)

## The separation principle
<!-- bite: 5c00e0ad-b599-4912-825b-f74caf8c6413 -->

Now feed the estimate to the controller, $\mathbf{u} = -K\hat{\mathbf{x}}$. Here's the result that makes all this practical: **design the controller assuming you know the state perfectly, design the observer ignoring the controller, and put them together.** The closed-loop poles are just the two sets combined:

$$\text{eig}(A - BK) \ \cup \ \text{eig}(A - LC)$$

So the suspension with its observer has poles at $-8 \pm 8j$ and $-24 \pm 24j$, exactly as designed separately. This is genuinely surprising, because feedback loops normally interact strongly, and it's what makes state-space design usable: without it you'd have to design a $2n$-state system all at once.

## The two limits of separation
<!-- bite: e75dff4e-7ad8-44c6-b4c4-e25e8095f291 -->

1. **It holds exactly only for the linear model.** With nonlinearity, model error or saturation, controller and observer *do* interact, and an aggressive observer with a fast controller can misbehave together in ways neither does alone.
2. **Separation is about pole locations, not robustness.** An observer-based controller can have much worse margins than the state-feedback design it came from. The famous case: LQR has guaranteed margins, but LQR with a Kalman filter (LQG) has **none at all**. → [[control-theory/63-lqg-and-mpc|63 — LQG and MPC]]

## Worked example 1: scalar error dynamics with numbers
<!-- bite: 2be5c773-c731-40a1-9315-8dcf562d7232 -->

**Formula.** Error $e = x - \hat{x}$ obeys $\dot{e} = (A - LC)e$; measured directly means $C = 1$.

**Knowns:** $\dot{x} = -x + u$, observer gain $L = 4$, initial error $e(0) = 2$.

**Want:** the error pole, $e(0.5)$ with correction, and $e(0.5)$ for plain simulation without correction $= ?$

## Worked example 1 continued: scalar error dynamics with numbers
<!-- bite: db601333-a79c-4f2f-8541-71670f294133 -->

**Put in the values:** error pole $A - LC = -1 - 4 = \mathbf{-5}$, so $e(0.5) = 2e^{-2.5} = \mathbf{0.164}$. Plain simulation keeps the plant's own pole $-1$: $e(0.5) = 2e^{-0.5} = \mathbf{1.213}$. The correction term is what buys the faster decay — the error now dies five times faster than the plant itself.

![Estimation error starting at 2: the corrected observer error decays as 2 e to minus 5t reaching 0.164 at half a second, while plain open-loop simulation decays only as 2 e to minus t reaching 1.213.](images/ct-w32-40-scalar-error.svg)

## Worked example 2: placing a two-state observer gain
<!-- bite: 105c6b48-783a-4f3c-8e1f-4d92e27ead78 -->

**Formula.** Match $\det(sI - A + LC)$ to the target observer polynomial, the dual of coefficient matching in lesson 55.

**Knowns:** $A = \begin{bmatrix}0 & 1 \\ -4 & -2\end{bmatrix}$, $C = \begin{bmatrix}1 & 0\end{bmatrix}$, observer polynomial is $s^2 + (2 + l_1)s + (4 + 2l_1 + l_2)$, target $s^2 + 12s + 40$.

**Want:** $L = [l_1,\ l_2]^T$ and the observer poles $= ?$

## Worked example 2 continued: placing a two-state observer gain
<!-- bite: e07d9f49-1e5a-4dd0-8eb4-22678a509912 -->

**Put in the values:** $2 + l_1 = 12$ gives $l_1 = \mathbf{10}$; $4 + 20 + l_2 = 40$ gives $l_2 = \mathbf{16}$. So $L = \mathbf{[10,\ 16]^T}$ and the observer poles are $-6 \pm 2j$, the roots of $s^2 + 12s + 40$.

![Complex plane with observer poles at minus 6 plus 2j and minus 6 minus 2j, the roots of s squared plus 12s plus 40 placed by matching l1 equals 10 and l2 equals 16.](images/ct-w32-40-place-l.svg)

## Worked example 3: one innovation, two corrections
<!-- bite: 65f56ff7-2a54-4dee-b9c7-8f1f5f9a2183 -->

**Formula.** Observer correction is $L(y - C\hat{\mathbf{x}})$ added to $\dot{\hat{\mathbf{x}}}$; $y - C\hat{\mathbf{x}}$ is the innovation.

**Knowns:** suspension observer from this lesson, $L = [40,\ 768]^T$, measured position $y = 0.42$ m with estimated position $C\hat{\mathbf{x}} = 0.40$ m.

**Want:** the innovation and the correction added to each derivative $= ?$

## Worked example 3 continued: one innovation, two corrections
<!-- bite: 356a485e-1a96-4f2d-aa3e-905c1d72ce57 -->

**Put in the values:** innovation $= 0.42 - 0.40 = \mathbf{0.02}$ m. Corrections: $40 \times 0.02 = \mathbf{0.8}$ to $\dot{\hat{x}}_1$ and $768 \times 0.02 = \mathbf{15.36}$ to $\dot{\hat{x}}_2$. A two-centimetre disagreement produces a large second correction — which is precisely how sensor noise enters a fast observer.

![Bar chart of observer corrections for an innovation of 0.02 metres: channel 1 correction 0.8 in blue and channel 2 correction 15.36 in orange from gains 40 and 768, showing noise amplification in the second channel.](images/ct-w32-40-innovation.svg)

## Worked example 4: separation: the combined pole list
<!-- bite: e730ff72-d844-4edb-90fd-3f5b03c50752 -->

**Formula.** Combined poles are $\mathrm{eig}(A - BK) \cup \mathrm{eig}(A - LC)$; multiply the two quadratics for one polynomial.

**Knowns:** controller poles $-2 \pm 2j$ ($s^2 + 4s + 8$) and observer poles $-8 \pm 4j$ ($s^2 + 16s + 80$).

**Want:** the combined fourth-order polynomial $= ?$

## Worked example 4 continued: separation: the combined pole list
<!-- bite: b7304fe7-75e4-49b1-aa39-bd80202cc205 -->

**Put in the values:** $(s^2 + 4s + 8)(s^2 + 16s + 80) = \mathbf{s^4 + 20s^3 + 152s^2 + 960s + 640}$. No cross-term design was needed: each pair was placed separately and the union is the closed loop.

![Complex plane with the four separated poles: blue controller poles at minus 2 plus or minus 2j and green observer poles at minus 8 plus or minus 4j, designed independently and simply unioned.](images/ct-w32-40-separation.svg)

## Common pitfalls
<!-- bite: b594a42f-c555-4fbc-9b6c-8443d38cbca9 -->

1. **Running the model without correction.** Without the $L$ term, errors never shrink faster than the plant itself.
2. **Making the observer as slow as the controller.** The estimate isn't ready when it's needed.
3. **Making the observer extremely fast.** It passes measurement noise straight into the estimate.
4. **Assuming separation means robustness.** Check the combined margins.

5. **Confusing a big $L$ with a good observer.** Worked example 3: $l_2 = 768$ turns a 0.02 m innovation into 15.36 of correction — noise rides in on the same gain.
6. **Citing separation as robustness.** Worked example 4 unions pole locations only; margins of the combined loop must still be checked.
## Limits: observers in practice
<!-- bite: df7cae03-c5fe-419a-8cb0-9327fca03ea6 -->

- **Exact only for the exact linear model.** Model error and saturation couple controller and observer in ways separation does not predict.
- **Faster is not free.** Observer poles far left amplify measurement noise straight into the estimate and thence the control.
- **Observability is the entry ticket.** An unobservable unstable mode cannot be estimated by any gain (lesson 54).
- **The Kalman filter replaces placement-by-feel** when noise levels are known (lesson 57).

## Check your understanding
<!-- bite: 2481ebb2-96c5-4129-a4a2-a05dd6360ccc -->

Try each one before you open the answer.

1. <!-- q: mcq id="b6e2d0f5" -->
   What does a non-zero innovation $\mathbf{y} - C\hat{\mathbf{x}}$ tell the observer?

   - [ ] The plant is unstable
   - [x] Its estimate disagrees with the measurement, so it should correct
   - [ ] The sensor has failed
   - [ ] The controller gain is too high

   <details><summary>Answer</summary>

   The estimate predicts a different measurement from the one actually seen, so the estimate is wrong and $L$ pushes it back.

   </details>

2. <!-- q: exact id="3d8a0f17" answer="-7" accept="−7" -->
   A scalar plant $\dot{x} = -x + u$ is measured directly ($C = 1$). With observer gain $L = 6$, where is the observer's pole?

   <details><summary>Answer</summary>

   $A - LC = -1 - 6 = -7$.

   </details>

3. <!-- q: gap id="9c1e4b62" answers="30;204" -->
   $A = \begin{bmatrix}0 & 1 \\ -4 & -2\end{bmatrix}$, $C = \begin{bmatrix}1 & 0\end{bmatrix}$. The observer polynomial is $s^2 + (2 + l_1)s + (4 + 2l_1 + l_2)$. To get $s^2 + 32s + 268$, $l_1 = $ ___ and $l_2 = $ ___.

   <details><summary>Answer</summary>

   $2 + l_1 = 32$ gives $l_1 = 30$; $4 + 60 + l_2 = 268$ gives $l_2 = 204$.

   </details>

4. <!-- q: mcq id="0f7c3a58" -->
   A controller has poles at $-2 \pm 2j$. Where would a sensible observer put its poles?

   - [ ] At $-2 \pm 2j$, the same place
   - [x] Around $-6 \pm 6j$ to $-10 \pm 10j$
   - [ ] At $-200 \pm 200j$
   - [ ] At $-0.5 \pm 0.5j$

   <details><summary>Answer</summary>

   2 to 5 times faster than the controller. Much faster amplifies noise; slower leaves the controller using a stale estimate.

   </details>

5. <!-- q: open id="e48d2b39" -->
   State the separation principle, and say why it doesn't guarantee a robust design.

   <details><summary>Answer</summary>

   The poles of a controller using an observer's estimate are the controller's poles plus the observer's poles, so the two can be designed separately. But it only fixes pole locations for the exact linear model; it says nothing about margins, and an observer-based design can be much more fragile than the full-state design (LQG has no guaranteed margins).

   </details>

## Check your understanding: worked problems
<!-- bite: b5b6089d-e9af-47d8-85fb-f48fdbc0f471 -->

Work each one out on paper first, then type your answer.

1. <!-- q: exact id="e6aaf2e7" answer="-5" -->
   Scalar plant $\dot{x} = -2x + u$, measured directly, observer gain $L = 3$. Where is the observer pole?

   <details><summary>Answer</summary>

   $A - LC = -2 - 3 = \mathbf{-5}$.

   </details>

2. <!-- q: exact id="6b356837" answer="10" -->
   $A = \begin{bmatrix}0 & 1 \\ -9 & -4\end{bmatrix}$, $C = \begin{bmatrix}1 & 0\end{bmatrix}$ has observer polynomial $s^2 + (4 + l_1)s + (9 + 4l_1 + l_2)$. For $s^2 + 14s + \cdots$, what is $l_1$?

   <details><summary>Answer</summary>

   $4 + l_1 = 14$ gives $l_1 = \mathbf{10}$.

   </details>

3. <!-- q: exact id="102d91d5" answer="0.4" -->
   An estimate says $\hat{x} = 1.0$, the measurement is $y = 1.2$, and $L = 2$ (scalar). What correction rate does the innovation add?

   <details><summary>Answer</summary>

   Innovation $= 1.2 - 1.0 = 0.2$; correction $= L \times 0.2 = \mathbf{0.4}$.

   </details>

4. <!-- q: mcq id="804241fe" -->
   An observer's poles are placed at the same speed as the controller's. What goes wrong first?

   - [ ] Nothing; equal speed is ideal
   - [x] The estimate lags, so the controller acts on stale states
   - [ ] The gain matrix stops existing
   - [ ] Separation fails mathematically

   <details><summary>Answer</summary>

   The estimate is not ready when the controller needs it. Observer poles are usually 2 to 5 times faster.

   </details>

5. <!-- q: mcq id="568cdc3a" -->
   The separation principle guarantees which of these?

   - [ ] Good robustness margins
   - [x] Pole locations of the combined loop for the exact linear model
   - [ ] No sensor noise amplification
   - [ ] Integral action for free

   <details><summary>Answer</summary>

   Separation fixes pole locations only. Margins, noise and nonlinearity are untouched — LQG famously has no guaranteed margins.

   </details>


## Before moving on
<!-- bite: e21aefb5-3fae-4807-8995-14472aba30b9 -->

You can design an observer by placing its poles and explain separation. **Next:** [[control-theory/57-kalman-filter|57 — The Kalman Filter]], which chooses $L$ optimally when the sensors and the model are both noisy.

## Related
<!-- bite: 58c43621-86ae-44dc-9b73-bd6db5c1847d -->

- Previous: [[control-theory/55-pole-placement|55 — Pole Placement]] — the dual design this lesson mirrors.
- [[robotics/14-state-estimation-and-filtering|Robotics: State Estimation and Filtering]]
- [[control-theory/index|Control theory map]]

## About this lesson
<!-- bite: 98c666da-491b-4ffc-abb5-09f43a2f6d0d -->

**Level:** Advanced. **Covers:** why plain simulation fails, the Luenberger observer and the innovation, error dynamics, placing observer poles, and the separation principle with its limits, worked on the suspension.

**Where it sits:** lesson 56 of 88, part 1 of 2 on estimation.

**Source:** `[reference]`, assembled from standard control texts. The observer simulation comes from `scripts/diagrams/control_theory.py`.
