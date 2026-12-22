---
id: 30283b40-e0c0-43bc-8883-eb15bf4c7375
---

# What Control Theory Is 2: Costs, Feedforward and Requirements

Feedback has a price, a partner called feedforward, and a list of numbers that say whether a loop is good.

## Before you start
<!-- bite: cad0d58f-e293-4e01-a0d3-e729ac15324e -->

You should have read [[control-theory/01-what-control-theory-is-1|01 — What Control Theory Is 1: The Feedback Loop]].

After this lesson you will be able to:

1. list four things feedback costs, and say which one is the central risk;
2. explain how feedforward differs from feedback, and why good designs use both;
3. name the six requirements a control loop is judged on;
4. say what SISO and MIMO mean, and how classical and modern control differ.

## What this lesson covers
<!-- bite: 9f2a209b-4036-45ab-b6fb-f9a656065f5b -->

Remember the cruise control from [[control-theory/01-what-control-theory-is-1|lesson 01]]? Closing the loop made the car shrug off a hill and a wrong drag figure. That makes feedback sound like magic. This lesson is the honest other half: what feedback costs, what to add when feedback alone is too slow, and how engineers write down what "good control" means, so you can tell a good loop from a bad one with numbers.

## Think of it like this
<!-- bite: c2da3898-c964-4f4e-a7f6-fef1d8404d18 -->

You're steering a bicycle while looking only at the road right under your front wheel. You'll stay up, but you'll wobble, and you'll only react to a bend once you're already in it. If you also look ahead and start turning before the bend, most of the steering is done in advance and your eyes on the wheel only fix the small misses.

**Where the analogy stops working.** On a bike, looking ahead uses your eyes. In a machine, "looking ahead" means using a model or a measured disturbance, and it is only as good as that model. If the model is wrong, feedforward is wrong with full confidence.

## What feedback costs
<!-- bite: 9cefa132-01e6-48a7-92bf-96236ef91574 -->

1. **It can make a calm system unstable.** This is the central risk. Gain plus delay can make a loop correct too late and too hard, then overcorrect the other way, again and again. You know this from a shower: turn it hotter, feel nothing, turn it more, then both turns arrive and you're scalded. → [[control-theory/23-stability-1|23 — Stability 1: What Stability Means and the Routh Array]]
2. **It amplifies sensor noise.** The controller can't tell a real error from a noisy reading, so it acts on both. High gain means a jittery actuator.
3. **It needs a sensor.** Sensors cost money, add delay, and fail. A failed sensor is worse than none, because the controller acts confidently on rubbish.
4. **Speed and robustness pull against each other.** A faster loop tolerates less model error. This isn't a gap in our methods; it's a law, called the **waterbed effect**: push the loop's error down at some frequencies and it must rise at others. → [[control-theory/52-nyquist-4|52 — Nyquist 4: Uncertainty and Fundamental Limits]]

## Feedforward: acting before the error
<!-- bite: 3bdbc224-8c9f-4a8e-a9cf-0b7069f38951 -->

Feedback is reactive: an error must exist before it can correct it. **Feedforward** is predictive: it acts on something you know or can measure before any error appears, such as the planned path or a measured disturbance.

![A block diagram with feedforward and feedback together: the reference goes both through a feedforward block and, after subtracting the measured output, through the feedback controller; the two commands are added and sent to the plant.](images/ct-feedforward.svg)

## Feedforward on the car
<!-- bite: 8da0616a-b37a-435a-a2eb-2e66cc4f82e9 -->

Back to the car. A navigation map knows the hill is coming and how steep it is. A feedforward term adds the 300 N the hill needs at the moment the hill starts, so the speed barely dips. Feedback then cleans up whatever the map got wrong.

Remember this one: **feedforward does the bulk of the work using the model; feedback fixes what the model missed.** A robot arm computes most of its torque from the planned motion and uses feedback only for the leftovers.

## The six requirements
<!-- bite: 1f8dd753-d8e0-429a-b9b8-13952913aa8f -->

What "good control" means, written as things you can measure. These become the specification you design against.

1. **Stability.** Non-negotiable. A bounded input must give a bounded output.
2. **Steady-state accuracy.** Does the output reach the reference? What's left over is the **steady-state error**. Our car's 1.82 m/s gap is one.
3. **Speed.** The **rise time** is how long it takes to get near the target; the **settling time** is how long until it stays within a small band around it.
4. **Overshoot.** How far past the target it goes. A lift that overshoots a floor by 10% is unacceptable however fast it is.
5. **Robustness.** Does it still work when the plant isn't quite what you modelled?
6. **Actuator limits.** Every real actuator saturates. A design that asks a 100 N motor for 500 N is not a design.

These fight each other. **A faster response usually means more overshoot and less robustness.** Control design is choosing where to sit on that trade, on purpose.

## One input or many
<!-- bite: bde038c8-8019-497a-94f1-d34acb4f3703 -->

**SISO** means single input, single output: one actuator, one sensor. The cruise control is SISO: one engine force, one speed. Most of classical control is SISO.

**MIMO** means multiple inputs, multiple outputs, usually **coupled**, so changing one input moves several outputs. A drone has four motors and six ways to move (three directions, three rotations); speeding up one motor changes its height, its tilt and its spin at once.

Coupling is what makes MIMO hard: you can't tune each loop alone, because each one disturbs the others. **State-space methods handle MIMO naturally**, which is the main reason they exist. → [[control-theory/56-state-space-1|56 — State Space 1: States and the State Equation]]

## The two traditions
<!-- bite: 197c31af-da6d-4615-ba73-ec3e4dc645cc -->

The field looks like two subjects because it grew up twice.

**Classical control (1930s to 1950s)** uses transfer functions, Bode and Nyquist plots, root locus and PID. It was built for telephone amplifiers and wartime gun aiming. It is graphical, intuitive, mostly SISO and enormously practical: most working engineers use it.

**Modern control (1960s on)** uses state space and matrices. It was built for aerospace, where many inputs and best-possible answers mattered. It handles MIMO, nonlinearity and optimisation, and is less intuitive. The Kalman filter and LQR come from here, and the Apollo guidance computer is its famous user.

Neither replaced the other. This subject teaches modelling and classical control first ([[control-theory/03-modelling-1|lesson 03]] to [[control-theory/55-inverse-nyquist-plots-2|lesson 55]]), because its intuition carries over, then modern control ([[control-theory/56-state-space-1|lesson 56]] to [[control-theory/85-digital-control-4|lesson 85]]), then nonlinear systems ([[control-theory/86-nonlinear-systems|lesson 86]] to [[control-theory/115-adaptive-control-mrac-and-self-tuning-regulators|lesson 115]]).

## Where control shows up
<!-- bite: 1f4bd7d6-8c72-4b6a-80d4-51932f6257c9 -->

Not just in machines:

1. **Mechanical**: robots, vehicles, aircraft, machine tools. → [[robotics/index|Robotics]]
2. **Electrical**: power supplies, motor drives, op-amp circuits.
3. **Process**: chemical plants, refineries, air conditioning.
4. **Biology**: your body holds its temperature and blood sugar with feedback loops that evolved long before anyone wrote them down.
5. **Economics**: a central bank setting interest rates is a controller with a very long delay, which is exactly why it is hard.
6. **Computing**: the internet slowing senders down when it's busy, and cloud services adding servers under load. → [[networking/08-congestion-control|Congestion Control]]

That last one is worth taking seriously. Autoscaling on CPU usage has every classical problem: the sensor lags (metrics are averaged), the actuator lags (servers take minutes to boot), and it oscillates for the reasons this subject explains.

## Worked example 1: feedforward does the bulk, feedback the rest
<!-- bite: 40a234b3-57ab-450d-9854-0be2ec02f761 -->

**Formula.** The total push is the feedforward plus the feedback: $u = u_{ff} + K_p(r - v)$. At steady speed $u_{ff} + K_p(r - v) - d = bv$ against a hill force $d$, so $v = (u_{ff} + K_pr - d)/(K_p + b)$.

**Knowns:** drag $b = 50$ N per m/s, feedback gain $K_p = 400$ N per m/s of error, reference $r = 20$ m/s, a hill of $d = 240$ N starting at $t = 20$ s, and a map that can add feedforward at the same moment.

**Want:** the steady speed on the hill with no feedforward, with a perfect 240 N feedforward, and with an understated 180 N feedforward $= ?$

## Worked example 1 continued: feedforward does the bulk, feedback the rest
<!-- bite: e0818603-29a6-4b19-bdf8-4d90f80d508c -->


**Put in the values:** no feedforward $(8000 - 240)/450 = \mathbf{17.24}$ m/s. Perfect feedforward $(240 + 8000 - 240)/450 = \mathbf{17.78}$ m/s — the same as on flat road, because the feedforward cancels the hill before any error appears. Understated feedforward $(180 + 8000 - 240)/450 = \mathbf{17.64}$ m/s: most of the hill is gone, and feedback quietly makes up the missing 60 N through a slightly larger error. That division of labour is the point: feedforward is fast but only as right as the map; feedback is slower but never believes the map.

![Cruise control on a 240 newton hill starting at 20 seconds, with drag 50, feedback gain 400 and a 20 metre per second reference. With no feedforward the car settles at 17.24 metres per second. A feedforward of 240 newtons cancels the hill and it stays at 17.78. A feedforward of only 180 newtons settles at 17.64.](images/sweep-w29-02-feedforward.svg)

## Worked example 2: marking a loop against the six requirements
<!-- bite: 88b43a74-cb2f-4058-bd36-78c9dcf3d932 -->

**Formula.** Overshoot percent $= \dfrac{\text{peak} - \text{target}}{\text{target}} \times 100$ for a step from rest; steady-state error $= \text{reference} - \text{final value}$.

**Knowns:** a heater must raise a room by a step of 40 °C (say from 20 °C to a 60 °C tank). Its response is second order with $\zeta = 0.65$ and $\omega_n = 1.5$ rad/s. The specification allows at most 5% overshoot, and the heater can command at most 600 W.

**Want:** the peak rise, the overshoot percent, and the verdict against each line $= ?$

## Worked example 2 continued: marking a loop against the six requirements
<!-- bite: 7d6c327e-5398-46f5-a75a-979ada80cc31 -->


**Put in the values.** The step response peaks at a rise of $\mathbf{42.72}$ °C after about 2.76 s, i.e. 62.72 °C absolute. Overshoot $= (42.72 - 40)/40 \times 100 = \mathbf{6.8\%}$ — over the 5% line, so the loop **fails on overshoot** however fast it rises. It settles at exactly 40 °C rise, so steady-state error is **0** and accuracy passes. And a design whose peak command is 750 W fails the actuator line before it starts: no amount of tuning arithmetic makes a 600 W heater supply 750 W. Requirements are a checklist, and a loop must pass every line, not average them.

![A temperature step of 40 degrees with damping ratio 0.65 and natural frequency 1.5 per second. The output peaks at a rise of 42.72 degrees at about 2.76 seconds, 6.8 percent overshoot, then settles at the wanted 40 degrees rise.](images/sweep-w29-02-requirements.svg)

## Worked example 3: robustness, counted
<!-- bite: 1731ffd9-150f-4faa-a776-6c2030c2b00e -->

**Formula.** Open loop: $v = u/b$. Closed loop: $v = K_pr/(K_p + b)$, with the _real_ $b$ substituted in each.

**Knowns:** a vehicle must hold $r = 25$ m/s. The open-loop setting was chosen for a modelled drag $b = 50$ N per m/s, giving $u = 1250$ N. The real drag is 65 N per m/s. The closed-loop alternative uses $K_p = 450$ N per m/s.

**Want:** the real steady speed each way $= ?$

## Worked example 3 continued: robustness, counted
<!-- bite: 9075f989-56a7-4bc6-9896-2eed76dab895 -->


**Put in the values:** open loop $1250/65 = \mathbf{19.23}$ m/s, 23% slow. Closed loop $(450 \times 25)/(450 + 65) = 11250/515 = \mathbf{21.84}$ m/s, against 22.5 m/s with the modelled drag — a fall of only about 3%. Robustness is not a mood; it is this subtraction, done with the real numbers in place of the modelled ones.

![Robustness counted for a 25 metre per second reference. Open loop was set for drag 50 and gets 25 metres per second on paper but 19.23 with real drag 65. Closed loop with gain 450 settles at 22.5 on paper and 21.84 with the real drag, a fall of about 3 percent.](images/sweep-w29-02-robustness.svg)

## Common pitfalls
<!-- bite: 5415a756-ac22-45aa-9f28-9b3606093f99 -->

1. **Treating feedback as free.** Every loop can go unstable; every sensor adds noise and delay.
2. **Using only feedforward.** It can't correct anything, so any model error stays in the output.
3. **Judging a design on speed alone.** Check overshoot, robustness and the actuator command too.
4. **Tuning MIMO loops one at a time.** Coupled loops fight; tune them together.
5. **Marking a design on speed alone.** Worked example 2 settles exactly and rises fast, yet fails overshoot and the actuator limit. Check all six requirements.
6. **Trusting feedforward's number.** A map that says 180 N for a 240 N hill (worked example 1) leaves feedback to find the missing 60 N through an error. Feedforward with no feedback keeps the full mistake.

## Check your understanding
<!-- bite: ad760070-bdd1-4ba0-be51-f2bf18574286 -->

Try each one before you open the answer.

1. <!-- q: mcq id="7a13c9e4" -->
   Which of these is feedforward rather than feedback?

   - [ ] A heater that switches on when a thermometer reads below 20 °C
   - [x] A heater that turns up when an outdoor sensor reports the temperature outside has dropped
   - [ ] A speed controller that pushes harder when the car is slower than the setpoint
   - [ ] A level controller that opens a valve when the tank is too full

   <details><summary>Answer</summary>

   The outdoor sensor. It measures a disturbance (the cold outside) and acts before the room temperature falls. The others all wait for the controlled output itself to be wrong.

   </details>

2. <!-- q: mcq id="2f8b06d1" -->
   Which cost of feedback is the central risk?

   - [ ] It needs a sensor
   - [ ] It amplifies sensor noise
   - [x] It can make a stable system unstable
   - [ ] It needs a computer

   <details><summary>Answer</summary>

   Instability. Gain plus delay can make a loop overcorrect again and again. The other costs are real but rarely make a system dangerous.

   </details>

3. <!-- q: gap id="c5e2a790" answers="SISO;MIMO" -->
   A room heater with one thermometer is ___. A drone with four motors controlling height, tilt and spin is ___.

   <details><summary>Answer</summary>

   SISO (single input, single output), then MIMO (multiple inputs, multiple outputs).

   </details>

4. <!-- q: open id="94bd0e37" -->
   A lift reaches its floor quickly but goes 8 cm past it, then comes back. Which requirement does it fail, and why does that matter even though it is fast?

   <details><summary>Answer</summary>

   Overshoot. Passengers would be jolted and the floor would not line up while it settles. Speed doesn't excuse it: requirements are separate, and a design must meet all of them.

   </details>

5. <!-- q: open id="e06a4f5b" -->
   Why do good designs use feedforward and feedback together instead of just one?

   <details><summary>Answer</summary>

   Feedforward acts before any error appears, so it is fast, but it relies on the model and can't fix the model's mistakes. Feedback fixes any error it sees, but only after the error appears. Together, feedforward does most of the work and feedback corrects what the model missed.

   </details>

## Limits: the requirements fight each other
<!-- bite: 141e0d6d-4796-4899-af33-c360e32904ec -->

- **Speed against robustness is a law, not a tuning gap.** The waterbed effect above means error pushed down at one frequency reappears at another; a faster loop tolerates less model error. [[control-theory/52-nyquist-4|Lesson 52]] makes this precise.
- **Every number here assumed the sensor and actuator are as specified.** A saturating actuator or a lagging sensor quietly rewrites the design — which is why the requirements list includes them as lines to check, not footnotes.
- **Feedforward has no error signal to hide behind.** It is exactly as good as its model and its measurement of the disturbance. Where neither exists, feedback is the only option.

## Check your understanding: worked problems
<!-- bite: 61455a2f-a7d0-4dcf-8e1e-85d1f5a2dea2 -->

Work each one out on paper first, then type your answer.

1. <!-- q: exact id="d3f9ff47" answer="17.5" sigfigs="3" -->
   A car with drag 40 N per m/s has feedback gain 360 N per m/s of error and a reference of 20 m/s. A measured hill of 200 N starts, and a feedforward adds 200 N at the same moment. What is the steady speed, in m/s?

   <details><summary>Answer</summary>

   $v = (200 + 360 \times 20 - 200)/(360 + 40) = 7200/400 = \mathbf{18.0}$ m/s, the same as on flat road: the feedforward cancels the hill, and only the feedback's own steady gap remains.

   </details>

2. <!-- q: exact id="13484f72" answer="12" accept="12%" -->
   A lift must rise exactly 3 m. Its measured peak rise is 3.36 m before it settles back. What is its overshoot, in percent?

   <details><summary>Answer</summary>

   $(3.36 - 3)/3 \times 100 = \mathbf{12\%}$ overshoot.

   </details>

3. <!-- q: exact id="b21c14c9" answer="0.4" sigfigs="2" -->
   A level controller is asked to hold a tank at 2.5 m. It settles at 2.1 m. What is the steady-state error, in metres?

   <details><summary>Answer</summary>

   $e_{ss} = 2.5 - 2.1 = \mathbf{0.40}$ m.

   </details>

4. <!-- q: mcq id="dae125ba" -->
   A motor drive's design calls for a peak command of 900 N of force. The fitted motor can supply at most 500 N. Which requirement fails, whatever the tuning?

   - [ ] Steady-state accuracy
   - [ ] Rise time
   - [x] Actuator limits
   - [ ] Robustness

   <details><summary>Answer</summary>

   Actuator limits. The specification asks the hardware for nearly twice what it can give; the loop will saturate, and the linear design no longer describes what happens.

   </details>

5. <!-- q: exact id="bd910ee1" answer="23.86" sigfigs="3" -->
   A vehicle's real drag is 90 N per m/s, not the modelled 60. With a feedback gain of 350 N per m/s and a 30 m/s reference, what is the closed-loop steady speed, in m/s?

   <details><summary>Answer</summary>

   $v = (350 \times 30)/(350 + 90) = 10500/440 = \mathbf{23.9}$ m/s. An open-loop setting chosen for drag 60 (a push of 1800 N) would instead fall to $1800/90 = 20$ m/s.

   </details>

## Before moving on
<!-- bite: 4708ce73-5ece-44bb-b7c7-baba0fb52cb3 -->

You can list feedback's costs, explain feedforward and name the six requirements. **Next:** [[control-theory/03-modelling-1|03 — Modelling 1: From Physics to Transfer Functions]], where we turn the car into an equation so we can predict all those numbers before building anything.

## Related
<!-- bite: b681ae65-ce52-4c10-8d93-9bf7acd52b88 -->

- Previous: [[control-theory/01-what-control-theory-is-1|01 — What Control Theory Is 1: The Feedback Loop]] — what feedback buys, with the cruise-control numbers worked example 1 here extends with feedforward.
- [[control-theory/index|Control theory map]]
- [[continuum-mechanics/index|Continuum Mechanics]]: the other engineering subject.

## About this lesson
<!-- bite: 70b88d24-e30b-4513-9216-982aedbec3a3 -->

**Level:** Beginner. **Covers:** what feedback costs, feedforward, the six requirements, SISO and MIMO, the classical and modern traditions, and where control shows up.

**Where it sits:** lesson 2 of 122, part 2 of 2 on what control theory is.

**Source:** `[reference]`, assembled from standard control texts. The original diagram comes from `scripts/diagrams/control_theory.py`; the new worked-example pictures come from `scripts/diagrams/control_sweep.py`, which asserts their numbers.
