---
id: a37da74b-180a-4cbe-b362-054fc97529ef
---

# Observers 2: Observers, Worked

**An observer is a model run alongside the plant that estimates the states you can't measure from the ones you can.**

## Before you start
<!-- bite: 62c81db8-8d68-4620-9a0a-adc7f2f44c57 -->

You should have read [[control-theory/66-observers-1|66 — Observers 1: The Luenberger Observer]], which covered estimating the states you can't measure with a model that corrects itself, and the separation principle. This lesson carries straight on from it.

## What an observer is
<!-- bite: e5bb2b07-bef2-4dc3-9aff-16878b4dc510 -->

Observers 1 built the Luenberger observer and its error dynamics. Can you choose its gain and check its poles with real numbers?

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

**Formula.** Match $\det(sI - A + LC)$ to the target observer polynomial, the dual of coefficient matching in [[control-theory/64-pole-placement-1|lesson 64]].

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
- **Observability is the entry ticket.** An unobservable unstable mode cannot be estimated by any gain ([[control-theory/62-controllability-and-observability-1|lesson 62]]).
- **The Kalman filter replaces placement-by-feel** when noise levels are known ([[control-theory/68-kalman-filter-1|lesson 68]]).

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
<!-- bite: 6f470c2c-2e67-42b9-bb18-3d31c0c0ea47 -->

You can design an observer by placing its poles and explain separation. **Next:** [[control-theory/68-kalman-filter-1|68 — The Kalman Filter 1: Predict, Update and Tuning]], which chooses $L$ optimally when the sensors and the model are both noisy.

## Related
<!-- bite: 1f690a3a-7b73-446d-b127-e1857c2dc420 -->

- Previous: [[control-theory/66-observers-1|66 — Observers 1: The Luenberger Observer]] — estimating the states you can't measure with a model that corrects itself, and the separation principle.
- [[robotics/14-state-estimation-and-filtering|Robotics: State Estimation and Filtering]]
- [[control-theory/index|Control theory map]]

## About this lesson
<!-- bite: d7c4224b-ea94-4221-9e7f-49b9a7408d11 -->

**Level:** Advanced. **Covers:** Observer error dynamics with numbers, a two-state observer gain, one innovation's correction, and separation's pole list.

**Where it sits:** lesson 67 of 122, part 2 of 2 on observers.

**Source:** `[reference]`, assembled from standard control texts. The observer simulation comes from `scripts/diagrams/control_theory.py`.
