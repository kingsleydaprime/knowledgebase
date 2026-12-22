---
id: 03729bbc-cb9e-46ca-9934-9ac9d08b3f91
---

# The Kalman Filter 2: The Kalman Filter, Worked

**The Kalman filter estimates a system's state by blending a model's prediction with a noisy measurement, each weighted by how much it is trusted.**

## Before you start
<!-- bite: 82ede5b1-071b-4ab1-8fdf-a9bf572b1e5e -->

You should have read [[control-theory/68-kalman-filter-1|68 — The Kalman Filter 1: Predict, Update and Tuning]], which covered the best estimator when sensors and model are both noisy: the update, tuning and checking it. This lesson carries straight on from it.

## What the Kalman filter does
<!-- bite: 13daa348-729d-42fb-af8f-c1b6fcebfa27 -->

The Kalman Filter 1 ran the Kalman update and showed how to tune it. Can you run full cycles by hand and find where the gain settles?

## Worked example 1: one full predict and update cycle
<!-- bite: 604caaf7-8540-47fd-be21-65457a1de55a -->

**Formula.** Predict: $\hat{x}^- = A\hat{x} + Bu$, $P^- = AP A^T + Q$. Update: $K = P^-/(P^- + R)$, $\hat{x} = \hat{x}^- + K(y - \hat{x}^-)$, $P = (1 - K)P^-$.

**Knowns:** scalar $A = 1$, $B = 0$, $Q = 0.3$, $R = 0.8$; previous estimate $10$ with $P = 0.7$; measurement $y = 11.2$.

**Want:** $P^-$, $K$, the new estimate, and the new $P$ $= ?$

## Worked example 1 continued: one full predict and update cycle
<!-- bite: 06d1b53f-9957-4ed5-99b3-7ecd83499a9e -->

**Put in the values:** predict: $\hat{x}^- = 10$, $P^- = 0.7 + 0.3 = \mathbf{1.0}$. Gain: $K = 1.0/(1.0 + 0.8) = \mathbf{0.556}$. Update: $\hat{x} = 10 + 0.556 \times 1.2 = \mathbf{10.667}$. Variance: $P = (1 - 0.556) \times 1.0 = \mathbf{0.444}$ — below both the predicted $1.0$ and the sensor's $0.8$.

![Bar chart of one predict and update cycle: predicted value 10 in grey, sensor reading 11.2 in orange, and updated estimate 10.67 in blue with gain 0.556 leaning towards the reading.](images/ct-w32-41-predict-update.svg)

## Worked example 2: two cycles of the variance sawtooth
<!-- bite: 5cb07198-77e6-4a41-b603-347f3408f945 -->

**Formula.** Each cycle: $P^- = P + Q$ (here $A = 1$), then $K = P^-/(P^- + R)$, $P = (1 - K)P^-$.

**Knowns:** $Q = 0.5$, $R = 1$, starting $P = 1$ before any measurement.

**Want:** $K$ and $P$ after each of two cycles $= ?$

## Worked example 2 continued: two cycles of the variance sawtooth
<!-- bite: af11ba71-de2c-4cdb-94e5-52de26a203e9 -->

**Put in the values:** cycle 1: $P^- = 1.5$, $K = 1.5/2.5 = \mathbf{0.6}$, $P = \mathbf{0.6}$. Cycle 2: $P^- = 1.1$, $K = 1.1/2.1 = \mathbf{0.524}$, $P = \mathbf{0.524}$. The variance falls fast at first, then the sawtooth settles near the steady gain $0.5$ this lesson's earlier picture found.

![Error variance over two Kalman cycles with Q equals 0.5 and R equals 1: prediction jumps to 1.5 then 1.1 in orange, updates cut it to 0.6 then 0.524 in blue, settling towards a steady sawtooth.](images/ct-w32-41-two-steps.svg)

## Worked example 3: the steady gain for a noisy process model
<!-- bite: d5402d49-dfb6-48e4-8dd6-aabf5f48cc9c -->

**Formula.** Steady state: $P^-$ regenerates itself, $P^- = Q + (1 - K)P^-$ with $K = P^-/(P^- + R)$.

**Knowns:** $A = 1$, $C = 1$, $Q = 3$, $R = 1$.

**Want:** the steady predicted variance $P^-$ and gain $K$ $= ?$

## Worked example 3 continued: the steady gain for a noisy process model
<!-- bite: 70b6154d-4613-431f-897c-58431234f28a -->

**Put in the values:** with $m = P^-$, steady means $m - 3 = m/(m + 1)$, so $m^2 - 3m - 3 = 0$ and $m = (3 + \sqrt{21})/2 = \mathbf{3.791}$. Gain $K = 3.791/4.791 = \mathbf{0.791}$ — a poor model ($Q = 3$) makes the filter follow the sensor closely. Compare $K = 0.5$ at $Q = 0.5$: only the ratio $Q/R$ moved.

![Steady Kalman gain curve against process noise variance Q with R equals 1 and A equals 1: gain 0.5 at Q equals 0.5 rising to 0.791 at Q equals 3 and towards 1 for large Q.](images/ct-w32-41-steady-gain.svg)

## Common pitfalls
<!-- bite: f2093849-3d00-4bad-897d-d9f0faa7af65 -->

1. **Setting $Q = 0$.** The filter then trusts its model completely, and stops listening to sensors.
2. **Tuning on setpoint behaviour only.** Check the innovation.
3. **Starting overconfident.** A small $P_0$ with a wrong estimate takes ages to recover.
4. **Using an EKF far from its linearisation.** Start close, or use a UKF.

5. **Updating with $P$ where $P^-$ belongs.** Worked example 1: predict first ($P^- = 1.0$), then gain from $P^-$; using the old $P = 0.7$ understates the gain.
6. **Tuning $Q$ and $R$ separately forever.** Worked example 3: the settled gain depends on the ratio, so tune the ratio and stop.

## Limits: Kalman assumptions
<!-- bite: 456cb03a-3fc7-4c13-bcb4-2d2cf7071a16 -->

- **Gaussian, linear, white noise.** The optimality theorem needs all three; violating them (heavy-tailed sensor errors) needs outlier rejection or a particle filter.
- **$Q$ is usually a fudge.** In practice it absorbs unmodelled dynamics; the innovation check is how you know whether the fudge is honest.
- **Overconfident start, slow recovery.** A wrong estimate with small $P_0$ is hard to move; start unsure when you are.
- **Nonlinear versions can diverge.** The extended Kalman filter linearises about its own estimate; a bad start can run away.

## Check your understanding: worked problems
<!-- bite: bd226ecb-dd5e-4eec-b38c-fd90206f521f -->

Work each one out on paper first, then type your answer.

1. <!-- q: exact id="383e8fc5" answer="0.5" -->
   Predicted variance $P^- = 2$ and sensor variance $R = 2$ (scalar, $C = 1$). What is the Kalman gain?

   <details><summary>Answer</summary>

   $K = 2/(2 + 2) = \mathbf{0.5}$.

   </details>

2. <!-- q: exact id="311c7bc6" answer="9.8" -->
   Estimate $8$, gain $K = 0.9$, reading $10$. What is the updated estimate?

   <details><summary>Answer</summary>

   $8 + 0.9 \times (10 - 8) = \mathbf{9.8}$.

   </details>

3. <!-- q: exact id="216311f0" answer="1" -->
   Predicted variance $P^- = 4$ with gain $K = 0.75$. What is the variance after the update?

   <details><summary>Answer</summary>

   $P = (1 - 0.75) \times 4 = \mathbf{1}$.

   </details>

4. <!-- q: mcq id="9b813dc2" -->
   An innovation arrives six standard deviations from prediction. What is the standard first response?

   - [ ] Accept it; the filter is optimal
   - [x] Discard the reading as an outlier and keep predicting
   - [ ] Set $Q = 0$
   - [ ] Double $R$ permanently

   <details><summary>Answer</summary>

   Reject it. Most field failures are outliers (a reflected GPS signal, a corrupt packet), not tuning; one bad reading can wreck the estimate.

   </details>

## Before moving on
<!-- bite: 786e410c-f260-4275-adc1-2a6a2f80d087 -->

You can run a Kalman update by hand, tune $Q$ and $R$, check the innovation and pick a nonlinear variant. That finishes estimation. **Next:** [[control-theory/70-optimal-control-1|70 — Optimal Control 1: The Performance Index and the Discrete Recipe]], which chooses the *controller* by optimisation, the mirror image of what the Kalman filter does for the estimate.

## Related
<!-- bite: da092a24-de94-4920-aaff-9e5315cc7f50 -->

- Previous: [[control-theory/68-kalman-filter-1|68 — The Kalman Filter 1: Predict, Update and Tuning]] — the best estimator when sensors and model are both noisy: the update, tuning and checking it.
- [[control-theory/projects|Projects]]: a Kalman filter on real phone data.
- [[robotics/14-state-estimation-and-filtering|Robotics: State Estimation and Filtering]]
- [[control-theory/index|Control theory map]]

## About this lesson
<!-- bite: 0de5a049-1eb2-433c-bc06-8550a2d5e318 -->

**Level:** Advanced. **Covers:** One full predict and update cycle, two cycles of the variance sawtooth, and the steady gain for a noisy model.

**Where it sits:** lesson 69 of 121, part 2 of 2 on the kalman filter.

**Source:** `[reference]`, assembled from standard control texts. The simulated filter comes from `scripts/diagrams/control_theory.py`, using a fixed random seed so the picture is reproducible.
