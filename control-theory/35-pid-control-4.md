---
id: 0029b1a1-d040-4066-ac06-45630d93eb0f
---

# PID Control 4: Setpoint Weighting, Implementation and Cascade

**Implementing a PID controller is turning its three gains into code that runs safely on a real machine, including setpoint weighting and cascade loops.**

## Before you start
<!-- bite: 58f2c56d-58a1-4acd-a53a-4390b117ea31 -->

You should have read [[control-theory/34-pid-control-3|34 — PID Control 3: Tuning by Hand, Ziegler–Nichols and Lambda]], which covered choosing the three gains by hand, by the Ziegler–Nichols recipes and by lambda tuning. This lesson carries straight on from it.

## What implementing a PID controller involves
<!-- bite: a53ed3c8-5f76-47ce-a885-1b88c5972ba2 -->

PID Control 3 gave you the three gains. How do those gains become a controller that runs safely in real code?

## Setpoint weighting
<!-- bite: c7119227-976e-4aa4-9bde-2d3cf4d932f3 -->

One more knob, because following the setpoint and rejecting disturbances want different tunings:

$$u = K_p(\beta r - y) + K_i\int(r - y)\,dt - K_d\frac{dy}{dt}$$

$\beta$ is between 0 and 1. With $\beta = 1$ this is the standard PID; with $\beta = 0$ the P term only sees the measurement. Tune the gains for disturbance rejection (usually what matters), then lower $\beta$ to soften the setpoint response, without retuning anything.

## Seeing β at work
<!-- bite: a7546286-cc3e-4235-a60d-b42e466e0763 -->

![The Ziegler-Nichols PID with three values of beta. Setpoint step at 0 s, a load pushing the plant down at 60 s. Beta = 1: 49 percent overshoot; 0.5: 10 percent; 0: 5 percent. After 60 s the three curves lie on top of each other, a dip of 0.13 for every beta.](images/sweep-setpoint-weighting.svg)

The aggressive Ziegler–Nichols gains, kept as they are, with three values of $\beta$. Before 60 s, the setpoint step: $\beta = 1$ overshoots by 49%, $\beta = 0.5$ by 10%, $\beta = 0$ by 5%. At 60 s a load knocks the output down, and from there the three curves are one: the same dip of 0.13 and the same recovery. $\beta$ only softened the setpoint response, which is exactly what it's for.

## Worked example 4: setpoint weighting at one instant
<!-- bite: 6da7226c-0ec5-445b-a765-e0c0da0c41be -->

**Formula.** $u = K_p(\beta r - y) + K_i\int e\,dt - K_d\,dy/dt$. Only the $K_p$ term sees $\beta$.

**Knowns:** $K_p = 4$, $r = 10$, $y = 0$ at the instant of a setpoint step, integral contribution already $+6$, derivative contribution 0.

**Want:** $u$ for $\beta = 1$, $0.5$ and $0 = ?$

## Worked example 4 continued: setpoint weighting at one instant
<!-- bite: be1259ee-6ac5-43b2-83b3-01c114537813 -->

**Put in the values.** $\beta = 1$: $4(10 - 0) + 6 = \mathbf{46}$. $\beta = 0.5$: $4(5 - 0) + 6 = \mathbf{26}$. $\beta = 0$: $4(0 - 0) + 6 = \mathbf{6}$. The integral term — the disturbance-fighting part — is untouched; only the setpoint kick is softened, which is exactly the trade $\beta$ exists to make.

![Bar chart of total push u for setpoint weighting beta equals 1, 0.5 and 0 with Kp equals 4, r equals 10, y equals 0 and integral contribution 6, showing totals 46, 26 and 6.](images/ct-w30-22-we4-beta.svg)

## Implementation: the car as a program
<!-- bite: 419176b0-550b-473c-8018-3805ca42bc1a -->

Here is a complete discrete PID with every fix applied, running on the car: 1000 kg, drag 50 N per m/s, engine limited to 0 to 3000 N, sampled every 0.1 s. Save it as `pid_car.py` in any folder and run `python3 pid_car.py` from that folder. It runs the same controller twice, with and without anti-windup.

```python
"""A discrete PID speed controller on the car, with and without anti-windup.

Run:  python3 pid_car.py
The car: mass 1000 kg, drag 50 N per m/s, engine force limited to 0..3000 N.
"""
M, B = 1000.0, 50.0          # car mass (kg) and drag (N per m/s)
U_MIN, U_MAX = 0.0, 3000.0   # engine force limits (N)
DT = 0.1                     # controller sample time (s)


class PID:
    def __init__(self, kp, ki, kd, beta=1.0, alpha=0.8, anti_windup=True):
        self.kp, self.ki, self.kd, self.beta, self.alpha = kp, ki, kd, beta, alpha
        self.anti_windup = anti_windup
        self.integral = 0.0          # the I term, in newtons
        self.prev_y = None           # last measurement, for the D term
        self.d_filt = 0.0            # filtered rate of change of the measurement

    def update(self, r, y):
        e = r - y
        p = self.kp * (self.beta * r - y)                  # P, with setpoint weighting
        self.integral += self.ki * e * DT                   # I
        dy = 0.0 if self.prev_y is None else (y - self.prev_y) / DT
        self.d_filt = self.alpha * self.d_filt + (1 - self.alpha) * dy
        d = -self.kd * self.d_filt                          # D on the measurement: note the minus
        self.prev_y = y
        u = p + self.integral + d
        u_sat = min(max(u, U_MIN), U_MAX)
        if self.anti_windup and u != u_sat:
            self.integral -= self.ki * e * DT               # undo this sample's integration
        return u_sat


def run(ctrl, r=20.0, t_end=40.0):
    v, t, peak, log = 0.0, 0.0, 0.0, {}
    for k in range(int(t_end / DT) + 1):
        t = k * DT
        if k % 50 == 0:
            log[round(t)] = v
        u = ctrl.update(r, v)
        v += DT * (u - B * v) / M            # the plant: m dv/dt = u - b v (Euler step)
        peak = max(peak, v)
    return peak, log


for name, aw in (('with anti-windup', True), ('without anti-windup', False)):
    peak, log = run(PID(kp=500, ki=100, kd=0, anti_windup=aw))
    print(f'{name}: peak {peak:.2f} m/s')
    print('  t (s): ' + ' '.join(f'{t:>5}' for t in log))
    print('  v    : ' + ' '.join(f'{v:5.2f}' for v in log.values()))
```

## Implementation: what it prints
<!-- bite: d40b5a7b-5073-4f9f-9e06-7050410c268a -->

The output, which you should get exactly, since nothing in it is random:

```text
with anti-windup: peak 20.23 m/s
  t (s):     0     5    10    15    20    25    30    35    40
  v    :  0.00 13.30 19.52 20.23 20.11 20.03 20.00 20.00 20.00
without anti-windup: peak 27.81 m/s
  t (s):     0     5    10    15    20    25    30    35    40
  v    :  0.00 13.30 23.65 26.88 22.42 20.45 20.02 19.98 19.99
```

Both runs are identical for the first 5 s, because the engine is at its 3000 N limit either way. Then they split: the wound-up integral carries the second car to 27.81 m/s. The simulation uses a simple Euler step for the plant, which is fine at this sample time; it isn't a model of a real car's engine.

## The details that matter in real code
<!-- bite: eaaa2741-5c99-464c-9ec7-54dc64c7835e -->

In order of how often they're got wrong:

1. **A fixed sample time.** The `DT` in the integral and derivative must match reality. Use a timer interrupt or a real-time loop, not `sleep()` in a while loop. If the time step really varies, measure it and use the measured value.
2. **Sample fast enough.** Roughly 10 to 20 samples per rise time. Too slow adds delay; too fast makes the derivative noisy. → [[control-theory/82-digital-control-1|82 — Digital Control 1: Sampling and the z-Transform]]
3. **Bumpless transfer.** Switching from manual to automatic, or changing gains live, must not jump the output. Set the integral so the new output equals the current one.
4. **Physical units.** Keep gains in real units (newtons per m/s), so wrong values look wrong.

There's also the **velocity form**: compute the *change* in output each sample and let the actuator accumulate it. It has no integral state to wind up, and bumpless transfer comes free, so PLCs use it to drive valves and stepper motors.

## Cascade control
<!-- bite: d136de38-5fe9-45f2-beee-9501e1f87def -->

When one loop isn't enough, the most useful next step is two loops, one inside the other. The outer loop controls what you care about, and its output becomes the **setpoint of the inner loop**, which controls something faster, closer to the actuator.

![Cascade control: the outer controller compares the reference with the slow measured output and sends a setpoint to the inner controller, which compares it with a fast inner measurement and drives the actuator and plant.](images/ct-cascade.svg)

## Cascade control: the rules
<!-- bite: 8420c493-5ba1-4b88-806b-9ef263f0856a -->

A robot joint is the standard example: position loop outside, commanding a speed; speed loop inside, commanding a motor current; current loop innermost. → [[robotics/index|Robotics]]

1. **The inner loop must be 5 to 10 times faster**, or the loops fight.
2. **Tune the inner loop first**, with the outer loop off, then close the outer loop around it.
3. The payoff: **the inner loop kills disturbances before they reach the outer one.**

## When PID isn't enough
<!-- bite: 0e47d336-ad35-47c4-8373-038f3d0293cd -->

PID is remarkable value for three numbers, but it has limits:

1. **Long dead time**: use a Smith predictor or model predictive control.
2. **Strongly coupled inputs and outputs**: loops fight each other. → [[control-theory/56-state-space-1|56 — State Space 1: States and the State Equation]] and LQR
3. **Hard limits on states**, not just inputs: model predictive control. → [[control-theory/80-lqg-and-mpc-1|80 — LQG and MPC 1: Lost Margins and Receding Horizons]]
4. **Strong nonlinearity** across the operating range: gain scheduling.
5. **A right-half-plane zero**: it caps the speed no matter how you tune ([[control-theory/04-modelling-2|lesson 04]]).

But start with PID. The usual failure isn't that PID was too weak; it's that it was tuned badly, written without anti-windup, or differentiating a noisy signal.

## Common pitfalls
<!-- bite: efcc35ad-7c25-409c-9cfb-c1cb9cd160b8 -->

1. **Using Ziegler–Nichols gains as final.** They give about 25% overshoot; halve and refine.
2. **Testing only setpoint changes.** Most loops spend their life rejecting disturbances.
3. **Sleeping instead of timing.** A wandering sample time changes your gains every sample.
4. **Closing the outer cascade loop first.** Inner first, always.

5. **Asking lambda smaller than the dead time.** Worked example 3: $\lambda = 3$ s with $\theta = 2$ s already doubles the gain of $\lambda = 8$ s for speed the delay will not deliver.
6. **Tuning on setpoint steps only, then wondering about loads.** Worked example 4's lesson: $\beta$ separates the two problems — tune for disturbances, soften the setpoint.

## Limits: recipes are starting points
<!-- bite: d3cb4059-5181-4ac3-8b79-8f454446e531 -->

- **Ziegler-Nichols aims aggressive on purpose** (quarter-decay, roughly 25% overshoot); treat its gains as a first guess to halve and refine, never a final answer.

- **Lambda tuning trusts the model.** Its calmness comes from $K$, $\theta$, $\tau$ being right; a wrong step-test model shifts the asked-for speed.

- **The car program is a model of a controller, not of a car.** Its Euler plant step and fixed sample time are teaching simplifications; real sample times jitter, which is why the details bite above insists on measured timing.

## Check your understanding
<!-- bite: 054cf9da-ee47-40c7-9439-0628d55cce12 -->

Try each one before you open the answer.

1. <!-- q: mcq id="6b1e2d94" -->
   In a cascade loop on a heat exchanger, which loop should be tuned first?

   - [x] The inner (fast) loop, with the outer loop off
   - [ ] The outer (slow) loop, with the inner loop off
   - [ ] Both at the same time
   - [ ] Whichever has the larger gain

   <details><summary>Answer</summary>

   The inner loop first. The outer loop's plant includes the closed inner loop, so it can only be tuned once the inner loop is working.

   </details>

2. <!-- q: open id="94e0c7b3" -->
   In the car program, the two runs are identical for the first 5 seconds and then split. Explain why.

   <details><summary>Answer</summary>

   For the first 5 s the error is so large that the controller asks for more than 3000 N, so the engine is at its limit in both runs and the car accelerates the same way. Meanwhile the run without anti-windup keeps adding to its integral. When the speed nears 20 m/s, that oversized integral keeps the engine pushing hard, and that car overshoots to 27.81 m/s.

   </details>

## Check your understanding: worked problems
<!-- bite: 7ba54aa5-2e59-47f6-be49-b02997fb5d2b -->

Work each one out on paper first, then type your answer.

1. <!-- q: exact id="4e2b91cd" answer="14" -->
   Setpoint weighting: $K_p = 5$, $r = 8$, $y = 2$, integral contribution $+4$, derivative contribution 0, and $\beta = 0.5$. What is $u$?

   <details><summary>Answer</summary>

   $u = K_p(\beta r - y) + 4 = 5(4 - 2) + 4 = 10 + 4 = \mathbf{14}$. At $\beta = 1$ it would be $5(8 - 2) + 4 = 34$.

   </details>

## Practice: tune the car yourself
<!-- bite: 5f230c3e-50c8-4ce8-a9c0-32eb47e01aeb -->

Using the program above, with anti-windup on:

1. Set `ki=0` and find, by trial, the smallest `kp` that gets within 0.5 m/s of 20 at $t = 40$ s. (Predict first from [[control-theory/26-steady-state-error-1|lesson 26]]: you need $1/(1 + K_p/50) \times 20 < 0.5$.)
2. Restore `ki=100` and try `kd=200` with `beta=1`, then `beta=0`. Watch the peak.
3. Change the engine limit to 1500 N. Does anti-windup still matter more or less?

**Done when:** you can predict, before running, whether a change raises or lowers the peak, and you're right at least four times out of five.

## Before moving on
<!-- bite: 31b306d6-63ea-4c6a-a29c-a4b61db0c3d1 -->

You can tune a PID by hand and by recipe, and you've run one with every practical fix. **Next:** [[control-theory/36-root-locus-1|36 — Root Locus 1: Sketching the Locus]]. Tuning showed that raising $K_p$ makes the loop oscillate and then go unstable. Root locus draws why: it shows the closed-loop poles moving as the gain changes.

## Related
<!-- bite: cb765446-7529-4fb3-8c9b-fd94b2a23b71 -->
- Previous: [[control-theory/34-pid-control-3|34 — PID Control 3: Tuning by Hand, Ziegler–Nichols and Lambda]] — choosing the three gains by hand, by the Ziegler–Nichols recipes and by lambda tuning.

- [[control-theory/82-digital-control-1|82 — Digital Control 1: Sampling and the z-Transform]]: sampling the controller properly.
- [[control-theory/projects|Projects]]: tune a PID on a simulated plant with dead time.
- [[control-theory/index|Control theory map]]

## About this lesson
<!-- bite: 10ff12d2-3a77-48a9-9099-ae3b5a047443 -->

**Level:** Intermediate. **Covers:** Setpoint weighting, a working PID program with every practical fix, and cascade control.

**Where it sits:** lesson 35 of 122, part 4 of 4 on PID control.

**Source:** `[reference]`, assembled from standard control texts. The program was run as shown; its output and [[control-theory/32-pid-control-1|lesson 32]]'s figures come from the same controller in `scripts/diagrams/control_theory.py`.
The new worked examples are pictured with `ct-w30-22-` images from `scripts/diagrams/control_wave30.py`, which asserts every Ziegler-Nichols, lambda and weighting number before drawing.
