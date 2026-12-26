---
id: 15f7704e-516d-41a9-998c-672bc30fc3cb
---

# Pumps and Turbines

**A pump and a water turbine are the same wheel, used in opposite directions.**

## Before you start
<!-- bite: 9b389ec7-b91a-428a-b55a-e3eeb42403a6 -->

- You know pressure as a height of liquid, $p = \rho g h$: [[physics/09-pressure-and-hydrostatics|Pressure and Hydrostatics]].
- You know Bernoulli's equation: [[physics/11-bernoulli-s-equation|Bernoulli's Equation]].
- You can find the force of a jet from its change of momentum: [[continuum-mechanics/20-conservation-laws-for-a-control-volume|Conservation Laws for a Control Volume]].

**After this lesson you will be able to:**

1. Find the power that a pump needs, and the power that a turbine gives.
2. Draw a velocity triangle, and find the head from it.
3. Find where a pump will work in a real pipe, and what happens when its speed changes.
4. Tell whether a pump will boil its own water, and choose the right kind of wheel for a job.

## What turbomachinery is
<!-- bite: 5eddf543-2b43-4298-931d-53b21c913c63 -->

In [[fluid-mechanics/11-ideal-and-two-dimensional-flow|ideal flow]] we saw that a wing pushes air down, and the air pushes the wing up. Now put many small wings on a wheel. Turn the wheel, and it pushes the fluid. Or let the fluid push the wheel. Which one do you want?

> **Turbomachinery is the family of machines that exchange energy between a moving fluid and a turning wheel with blades.**

There are only two sides to it:

1. **You give energy to the fluid**: pumps (for liquids), fans and compressors (for gases).
2. **You take energy from the fluid**: water turbines, wind turbines, steam and gas turbines.

The water pump behind the hostel, the fan on the ceiling, the turbines at Kainji and the engine of an aeroplane all belong here. A bicycle pump doesn't: it traps some air and pushes it, and has no wheel that turns in the flow.

![On the left a motor turns a wheel and the water leaves with more energy. On the right the water turns the wheel, which drives a generator.](images/pat-two.svg)

## Think of it like this
<!-- bite: 1aa622c5-6cd4-49cf-9de3-ad693eb63441 -->

You stand on a children's roundabout with a bucket of oranges. While it turns, you let an orange go at the edge. It flies away fast, although you never threw it. The turning did that. This is a pump: the fluid comes in at the middle, and leaves at the edge with speed.

Now stand still outside, and throw oranges at the seats of the roundabout. It begins to turn. This is a turbine.

Where it stops matching: oranges come one by one. In a pump the water fills every space between the blades, so its pressure grows too, and not only its speed.

## The parts, and their names
<!-- bite: 6157114b-42ab-400c-82ba-5a9edab0d7cb -->

1. **Impeller**: This is the turning wheel of a pump. In a turbine it is called the **runner** or the **rotor**.
2. **Eye**: This is the hole in the middle of the impeller, where the water comes in.
3. **Volute**: This is also called the **casing**. It is the snail-shaped house round the impeller. It grows wider along the way, so the water slows down, and its speed turns into pressure.
4. **Guide vanes**: These are blades that stand still. They send the flow into the wheel at the right angle.
5. **Shaft**: This is the bar that joins the wheel to a motor or a generator.
6. **Head**, $H$: This is the energy for each newton of fluid. It comes out in metres, so you can think of it as "how high could this lift the water?"

![A centrifugal pump from the front. Water enters at the eye, goes out between the curved blades of the impeller, and is collected by the volute, which gets wider towards the outlet.](images/pat-parts.svg)

## Power and efficiency
<!-- bite: bac8bfd3-1d0d-4458-89e5-8fae61d7fc73 -->

Lift $\rho g Q$ newtons of water through $H$ metres in every second, and you have done this much work each second:

$$P_w = \rho g Q H$$

- $Q$ is the flow in m³/s, and $H$ is the head in metres.
- $P_w$ is the **water power**, in watts.

No machine is perfect. Water rubs, leaks back and whirls. So a pump needs **more** than $P_w$ at its shaft, and a turbine gives **less**. The efficiency $\eta$ is always what you get, over what you pay:

$$\eta_{\text{pump}} = \dfrac{P_w}{P_{\text{shaft}}}, \qquad \eta_{\text{turbine}} = \dfrac{P_{\text{shaft}}}{P_w}$$

![Two rows of bars. For the pump the shaft power is the longer bar and the water power the shorter. For the turbine it is the other way round.](images/pat-power.svg)

## Worked example 1: water for a hostel, power from a river
<!-- bite: e4b0cab7-d844-4cfc-81b2-6e1b3e2f301f -->

(a) A pump lifts 0.02 m³ of water a second to a hostel tank, and the total head is 25 m. The pump's efficiency is 70%. Which motor does it need? (b) A small turbine takes 3 m³/s from a river with a head of 40 m. Its efficiency is 90%. What does it give? Take $\rho = 1000$ kg/m³ and $g = 9.81$ m/s².

**What we know:** (a) $Q = 0.02$ m³/s, $H = 25$ m, $\eta = 0.7$; (b) $Q = 3$ m³/s, $H = 40$ m, $\eta = 0.9$. **What we want:** $P_{\text{shaft}} = ?$ for each

**(a) The pump:**

$$\begin{aligned}
P_w &= \rho g Q H &&\text{put the values in} \\
P_w &= 1000 \times 9.81 \times 0.02 \times 25 &&\text{multiply the first two} \\
P_w &= 9810 \times 0.02 \times 25 &&\text{multiply the first two} \\
P_w &= 196.2 \times 25 &&\text{multiply} \\
P_w &= 4905 \text{ W}
\end{aligned}$$

$$\begin{aligned}
P_{\text{shaft}} &= \dfrac{P_w}{\eta} &&\text{put the values in} \\
P_{\text{shaft}} &= \dfrac{4905}{0.7} &&\text{divide} \\
P_{\text{shaft}} &= \mathbf{7007 \text{ W}}
\end{aligned}$$

So buy a 7.5 kW motor, which is the next size that shops sell.

**(b) The turbine:**

$$\begin{aligned}
P_w &= \rho g Q H &&\text{put the values in} \\
P_w &= 1000 \times 9.81 \times 3 \times 40 &&\text{multiply the first two} \\
P_w &= 9810 \times 3 \times 40 &&\text{multiply the first two} \\
P_w &= 29{,}430 \times 40 &&\text{multiply} \\
P_w &= 1{,}177{,}200 \text{ W}
\end{aligned}$$

$$\begin{aligned}
P_{\text{shaft}} &= \eta P_w &&\text{put the values in} \\
P_{\text{shaft}} &= 0.9 \times 1{,}177{,}200 &&\text{multiply} \\
P_{\text{shaft}} &= \mathbf{1{,}059{,}480 \text{ W}}
\end{aligned}$$

That is about 1.06 MW. Look again at where $\eta$ went: divide for a pump, multiply for a turbine.

![A pump lifts water 25 metres to a hostel tank and takes 7,007 watts. A turbine 40 metres below a river intake gives 1.06 megawatts.](images/pat-ex1.svg)

## Velocity triangles
<!-- bite: 748d11d0-f4b4-4cc1-be18-d0d9648e3478 -->

What happens inside the wheel? Sit on a blade, like an ant. You see the water slide along your blade. Somebody who stands beside the pump sees something else, because to them the blade itself is moving. So there are three speeds:

- $U$: the speed of the blade, $U = \omega r$.
- $W$: the speed of the water **along the blade**, as the ant sees it.
- $V$: the speed of the water as you see it from outside.

They add up like arrows: $\mathbf{V} = \mathbf{U} + \mathbf{W}$. That is the **velocity triangle**. From $V$ we need two parts: $V_r$, straight **out** from the middle, which carries the flow; and $V_t$, **along** the turning, which carries the energy.

The blade ends at an angle $\beta$, measured from the backwards direction of turning. So at the outlet

$$V_t = U - \dfrac{V_r}{\tan\beta}$$

Engineers give the turning speed as $N$, in turns a minute (rpm). To get $\omega$ in radians a second, use $\omega = \dfrac{2\pi N}{60}$.

![The outlet of a blade with its triangle. U is 15 along the turning, W runs back along the blade at 30 degrees, and V closes the triangle. The part of V along the turning is 9.80 and the part outwards is 3.](images/pat-triangle.svg)

## Euler's equation: where the head comes from
<!-- bite: 333d7053-a868-48e6-94ad-328692275297 -->

A force on the edge of a wheel, times the radius, is a torque. The water gains turning speed $V_t$ on its way out, so the wheel must push it round. Torque times $\omega$ is power. Divide the power by $\rho g Q$, and only this is left:

$$H = \dfrac{U_2 V_{t2} - U_1 V_{t1}}{g}$$

The 1 means the inlet, and the 2 means the outlet. This is **Euler's turbomachine equation**, and it is the most important line of this lesson. It holds for a pump, a fan and a jet engine.

- **Pump:** the water normally comes in without any turning, so $V_{t1} = 0$, and $H = \dfrac{U_2 V_{t2}}{g}$.
- **Turbine:** the water gives its turning away, so $H$ comes out negative. Swap the two terms to get what you win.

Nowhere does it say $\rho$. A pump lifts petrol to the same **height** as water. But the pressure and the power are smaller, because petrol is lighter.

![An impeller cut open. The water enters at radius r1 without turning, and leaves at radius r2 with the speed Vt along the turning.](images/pat-euler.svg)

## Worked example 2: the head of an impeller
<!-- bite: 81cbe277-da24-4e1e-a721-1799d16f7dd3 -->

An impeller has a radius of 0.10 m and turns at $\omega = 150$ rad/s (about 1,430 rpm). The water leaves outwards at $V_r = 3$ m/s, and the blade angle is $\beta = 30°$. It comes in without turning. Find the head in the ideal case.

**What we know:** $r_2 = 0.10$ m, $\omega = 150$ rad/s, $V_r = 3$ m/s, $\beta = 30°$, $V_{t1} = 0$. **What we want:** $U = ?$, $V_t = ?$, $H = ?$

$$\begin{aligned}
U &= \omega r_2 &&\text{put the values in} \\
U &= 150 \times 0.10 &&\text{multiply} \\
U &= \mathbf{15 \text{ m/s}}
\end{aligned}$$

$$\begin{aligned}
V_t &= U - \dfrac{V_r}{\tan\beta} &&\text{put the values in} \\
V_t &= 15 - \dfrac{3}{\tan 30°} &&\text{find the tangent} \\
V_t &= 15 - \dfrac{3}{0.577} &&\text{divide} \\
V_t &= 15 - 5.20 &&\text{subtract} \\
V_t &= \mathbf{9.80 \text{ m/s}}
\end{aligned}$$

$$\begin{aligned}
H &= \dfrac{U V_t}{g} &&\text{put the values in} \\
H &= \dfrac{15 \times 9.80}{9.81} &&\text{multiply on top} \\
H &= \dfrac{147}{9.81} &&\text{divide} \\
H &= \mathbf{15.0 \text{ m}}
\end{aligned}$$

A real pump of this size would give perhaps 11 m. The water doesn't follow the blades perfectly, and it rubs.

**Your turn.** Somebody cuts the impeller for straight blades, $\beta = 90°$. The rest stays. What is the head now?

<details><summary>Check</summary>

**What we know:** $U = 15$ m/s; at 90° the water leaves with $V_t = U$, because $W$ points straight out. **What we want:** $H = ?$

$$\begin{aligned}
H &= \dfrac{U V_t}{g} &&\text{put the values in} \\
H &= \dfrac{15 \times 15}{9.81} &&\text{multiply on top} \\
H &= \dfrac{225}{9.81} &&\text{divide} \\
H &= \mathbf{22.9 \text{ m}}
\end{aligned}$$

It is higher! But most pumps bend their blades back, because then the water leaves slower, less is lost, and the motor can't be overloaded when the flow grows.

</details>

## Worked example 3: a Pelton wheel
<!-- bite: 33d74f03-7748-4bd5-a569-dcf725711c88 -->

A jet hits the cups of a wheel, and each cup turns the water right back. How fast should the wheel run?

The cup runs away from the jet at $U$. So it feels the water arrive at only $V - U$, and sends it back at the same speed. The change is $2(V - U)$, as for the cup in the control volume lesson. The power is force times $U$:

$$P = 2\rho Q\,(V - U)\,U$$

Too slow a wheel ($U = 0$) gives no power, and neither does a wheel as fast as the jet ($U = V$). The best is exactly in the middle, $U = \dfrac V2$.

A jet of 0.05 m³/s comes from a head of 80 m. Find $V$, the best $U$ and the power.

**What we know:** $H = 80$ m, $Q = 0.05$ m³/s, $\rho = 1000$ kg/m³. **What we want:** $V = ?$, $U = ?$, $P = ?$

$$\begin{aligned}
V &= \sqrt{2gH} &&\text{put the values in} \\
V &= \sqrt{2 \times 9.81 \times 80} &&\text{multiply the first two} \\
V &= \sqrt{19.62 \times 80} &&\text{multiply} \\
V &= \sqrt{1569.6} &&\text{take the square root} \\
V &= \mathbf{39.6 \text{ m/s}}
\end{aligned}$$

$$\begin{aligned}
U &= \dfrac V2 &&\text{put the value in} \\
U &= \dfrac{39.6}{2} &&\text{divide} \\
U &= \mathbf{19.8 \text{ m/s}}
\end{aligned}$$

$$\begin{aligned}
P &= 2\rho Q\,(V - U)\,U &&\text{put the values in} \\
P &= 2 \times 1000 \times 0.05 \times (39.6 - 19.8) \times 19.8 &&\text{subtract in the bracket} \\
P &= 2 \times 1000 \times 0.05 \times 19.8 \times 19.8 &&\text{multiply the first two} \\
P &= 2000 \times 0.05 \times 19.8 \times 19.8 &&\text{multiply the first two} \\
P &= 100 \times 19.8 \times 19.8 &&\text{multiply the first two} \\
P &= 1980 \times 19.8 &&\text{multiply} \\
P &= \mathbf{39{,}204 \text{ W}}
\end{aligned}$$

Compare it with $\rho g Q H = 39{,}240$ W. At the best speed the wheel takes **everything** (the small gap is only rounding). The water falls out of the cup standing still, because it has nothing left to give.

![A jet hits a cup on a wheel, splits and turns back. Beside it, a graph of the power against the speed of the cup. It is zero at 0 and at 39.6 metres a second, and highest at 19.8.](images/pat-pelton.svg)

## The family: which wheel for which water?
<!-- bite: 81fbab7f-5c2f-4a29-a10d-680cc1772626 -->

| Kind | How the water goes | Best for |
| :-- | :-- | :-- |
| **Centrifugal pump** | in at the middle, out at the edge | high head, small flow: a hostel, a borehole |
| **Axial pump** | straight through, like a fan | low head, huge flow: draining a flood |
| **Pelton wheel** | a jet in open air hits cups | very high head: a mountain stream |
| **Francis turbine** | in at the edge, out along the middle | middle heads |
| **Kaplan turbine** | straight through; the blades can turn | low head, huge flow: a slow, wide river |

A Pelton wheel uses only the **speed** of the water, so it is called an **impulse** turbine. In a Francis or a Kaplan turbine the pressure also falls between the blades. Those are **reaction** turbines, and they must run full of water.

To choose with one number, use the **specific speed**. With $N$ in rpm, $Q$ in m³/s and $H$ in metres:

$$N_s = \dfrac{N\sqrt{Q}}{H^{3/4}}$$

A low $N_s$ (about 10 to 80) means a thin centrifugal wheel. From about 80 to 160 the flow goes out at a slant (mixed flow). Above that, take an axial wheel. The size of the machine isn't in it, only its shape.

![A chart with the flow growing to the right and the head growing upwards. Pelton sits at the top left, Francis in the middle, and Kaplan at the bottom right.](images/pat-family.svg)

## Where will the pump really work?
<!-- bite: 4fa83beb-8642-4126-b223-3fac5cbaa56d -->

A pump has no fixed flow. The higher it must push, the less it delivers. The maker draws this as the **pump curve**. The pipe has a curve too: it asks for the height $H_z$, and for more and more friction as the flow grows.

$$H_{\text{pump}} = H_0 - aQ^2, \qquad H_{\text{pipe}} = H_z + bQ^2$$

- $H_0$ is the head when a valve is closed and nothing flows.
- $a$ and $b$ are numbers from the maker's curve and from the pipe.

The pump speeds up the water until what it gives is exactly what the pipe asks for. So it settles where the two curves cross. This is the **operating point**. A good design puts it near the **best efficiency point**, where the pump wastes least.

![Head against flow. The pump curve falls from 32 metres and the pipe curve rises from 20. They cross at 0.02 cubic metres a second and 28 metres.](images/pat-curves.svg)

## Worked example 4: find the operating point
<!-- bite: a72fe2fb-9e62-499f-9598-06727bca452e -->

A pump has $H = 32 - 10{,}000\,Q^2$. The pipe to the tank asks for $H = 20 + 20{,}000\,Q^2$. Find the flow and the head.

**What we know:** the two curves. **What we want:** $Q = ?$, $H = ?$

$$\begin{aligned}
H_{\text{pump}} &= H_{\text{pipe}} &&\text{put the curves in} \\
32 - 10{,}000\,Q^2 &= 20 + 20{,}000\,Q^2 &&\text{add $10{,}000\,Q^2$ to both sides} \\
32 &= 20 + 30{,}000\,Q^2 &&\text{take 20 from both sides} \\
12 &= 30{,}000\,Q^2 &&\text{divide both sides by $30{,}000$} \\
0.0004 &= Q^2 &&\text{take the square root} \\
\mathbf{0.02 \text{ m}^3\text{/s}} &= Q
\end{aligned}$$

$$\begin{aligned}
H &= 20 + 20{,}000\,Q^2 &&\text{put the flow in} \\
H &= 20 + 20{,}000 \times 0.02^2 &&\text{square} \\
H &= 20 + 20{,}000 \times 0.0004 &&\text{multiply} \\
H &= 20 + 8 &&\text{add} \\
H &= \mathbf{28 \text{ m}}
\end{aligned}$$

Always put $Q$ into the **other** curve too: $32 - 4 = 28$. The same answer, so it is right. If the pipe gets old and rough, $b$ grows, the crossing moves to the left, and the students upstairs complain.

## Change the speed: the affinity laws
<!-- bite: 84a8a31b-fcf1-4ada-8737-5107ba8f4dc0 -->

Turn the same pump at another speed. $U$ and all the other speeds in the triangle grow together, so:

$$\dfrac{Q_2}{Q_1} = \dfrac{N_2}{N_1}, \qquad \dfrac{H_2}{H_1} = \left(\dfrac{N_2}{N_1}\right)^2, \qquad \dfrac{P_2}{P_1} = \left(\dfrac{N_2}{N_1}\right)^3$$

Flow goes with the speed, head with its square, power with its **cube**. These are the **affinity laws**. The efficiency stays about the same.

The cube is where the money is. If you need less water at night, don't close a valve and let the pump fight it. Slow the motor down.

## Worked example 5: slow the pump down
<!-- bite: d74317e6-29e4-4906-8be8-08bc51d2485d -->

At 1,450 rpm a pump gives 0.02 m³/s at 28 m and takes 8 kW. An electronic drive brings it down to 1,160 rpm. What does it give, and what does it take?

**What we know:** $N_1 = 1450$ rpm, $N_2 = 1160$ rpm, $Q_1 = 0.02$ m³/s, $H_1 = 28$ m, $P_1 = 8$ kW. **What we want:** the ratio $k = ?$, $Q_2 = ?$, $H_2 = ?$, $P_2 = ?$

$$\begin{aligned}
k &= \dfrac{N_2}{N_1} &&\text{put the values in} \\
k &= \dfrac{1160}{1450} &&\text{divide} \\
k &= \mathbf{0.8}
\end{aligned}$$

$$\begin{aligned}
Q_2 &= k\,Q_1 &&\text{put the values in} \\
Q_2 &= 0.8 \times 0.02 &&\text{multiply} \\
Q_2 &= \mathbf{0.016 \text{ m}^3\text{/s}}
\end{aligned}$$

$$\begin{aligned}
H_2 &= k^2 H_1 &&\text{put the values in} \\
H_2 &= 0.8^2 \times 28 &&\text{square} \\
H_2 &= 0.64 \times 28 &&\text{multiply} \\
H_2 &= \mathbf{17.9 \text{ m}}
\end{aligned}$$

$$\begin{aligned}
P_2 &= k^3 P_1 &&\text{put the values in} \\
P_2 &= 0.8^3 \times 8 &&\text{cube} \\
P_2 &= 0.512 \times 8 &&\text{multiply} \\
P_2 &= \mathbf{4.10 \text{ kW}}
\end{aligned}$$

A fifth less speed, and nearly half of the power is gone. But look at the head too: 17.9 m wouldn't reach a tank that stands 20 m up. Check that before you turn anything down.

![Three pairs of bars for flow, head and power at full speed and at 0.8 of the speed. They fall to 80, 64 and 51 per cent.](images/pat-affinity.svg)

## When a pump boils cold water
<!-- bite: 8d314e0f-5601-4f99-bb09-ea2ddd02006b -->

Water boils when its pressure falls low enough, even at 30 °C. At the eye of a pump the pressure is at its lowest. If it falls below the **vapour pressure** $p_v$, bubbles form. A moment later they reach the high pressure between the blades and collapse, each one like a tiny hammer. It sounds as if the pump is full of gravel, and it eats the metal. This is **cavitation**.

So work out how far you are from boiling, in metres of head. For a pump that stands $z$ metres **above** the water:

$$\text{NPSH} = \dfrac{p_{\text{atm}} - p_v}{\rho g} - z - h_f$$

- NPSH stands for **net positive suction head**. This one is what the place **gives** you.
- $h_f$ is the head lost by friction in the suction pipe.

The maker says how much the pump **needs**. The place must give more than the pump needs, with half a metre or more to spare.

![A pump stands above a well. The column of 9.9 metres that the air can push up is used by the height of 4 metres and friction of 1 metre, and 4.9 metres are left. The pump needs 3.](images/pat-npsh.svg)

## Worked example 6: how high may the pump stand?
<!-- bite: 28bbcfc9-af10-462e-a5a7-b03b21907bd5 -->

A pump stands 4 m above a well. Friction in the suction pipe takes 1 m. The air pressure is 101,300 Pa, and water at 30 °C has $p_v = 4{,}240$ Pa. The pump needs 3 m. Is it safe? How high could it stand at most?

**What we know:** $p_{\text{atm}} = 101{,}300$ Pa, $p_v = 4240$ Pa, $\rho g = 9810$ N/m³, $z = 4$ m, $h_f = 1$ m, needed 3 m. **What we want:** $\text{NPSH} = ?$, $z_{\max} = ?$

$$\begin{aligned}
\text{NPSH} &= \dfrac{p_{\text{atm}} - p_v}{\rho g} - z - h_f &&\text{put the values in} \\
\text{NPSH} &= \dfrac{101{,}300 - 4240}{9810} - 4 - 1 &&\text{subtract on top} \\
\text{NPSH} &= \dfrac{97{,}060}{9810} - 4 - 1 &&\text{divide} \\
\text{NPSH} &= 9.89 - 4 - 1 &&\text{take away 4} \\
\text{NPSH} &= 5.89 - 1 &&\text{subtract} \\
\text{NPSH} &= \mathbf{4.89 \text{ m}}
\end{aligned}$$

It needs 3 m and gets 4.89 m, so it is safe. Now let the place give exactly what the pump needs:

$$\begin{aligned}
\text{NPSH} &= 9.89 - z - h_f &&\text{put the values in} \\
3 &= 9.89 - z - 1 &&\text{take 1 from 9.89} \\
3 &= 8.89 - z &&\text{add $z$ to both sides} \\
3 + z &= 8.89 &&\text{take 3 from both sides} \\
z &= \mathbf{5.89 \text{ m}}
\end{aligned}$$

So a pump at the top can never suck water up from a deep borehole. That is why the pump goes down **into** the hole.

## Designing one, step by step
<!-- bite: 5ed8a127-0e8f-4afe-9ab3-f276cbaa6b5c -->

Your customer gives you two numbers: how much, and how high. Then:

1. **Choose the speed** of the motor, for example 1,450 rpm, and work out $N_s$. It tells you the shape of the wheel.
2. **Size the edge.** Choose $\beta$ and $V_r$. Euler's equation gives the $U$ that you need, and $r = \dfrac{U}{\omega}$ gives the radius.
3. **Size the opening.** The flow must fit through the edge of the wheel: $Q = 2\pi r b V_r$, where $b$ is the width.
4. **Check NPSH** at the eye.
5. **Test it on the computer.** One passage between two blades is cut into small cells, and a flow program solves the equations of [[continuum-mechanics/17-viscous-fluids-and-navier-stokes|Navier and Stokes]] in it, with a model for the turbulence. Look for places where the flow leaves the blade.
6. **Build a small one and test it.** Compare it with the computer, and change the blades.

Steps 1 to 3 take ten minutes on paper, and the computer may need days. Do the paper first. A program can polish a good design, but it won't tell you that you chose the wrong kind of wheel.

![Six boxes in a row that loops back: speed, edge, opening, cavitation, computer test, real test, and back to the edge if it isn't good enough.](images/pat-design.svg)

## Pumps and turbines on one page
<!-- bite: 11ee0e5d-bb05-425a-8810-a34d7925149c -->

1. **Water power:** $P_w = \rho g Q H$. Pump: divide by $\eta$. Turbine: multiply by $\eta$.
2. **Blade speed:** $U = \omega r$, with $\omega = \dfrac{2\pi N}{60}$.
3. **Outlet triangle:** $V_t = U - \dfrac{V_r}{\tan\beta}$.
4. **Euler:** $H = \dfrac{U_2V_{t2} - U_1V_{t1}}{g}$; for most pumps $V_{t1} = 0$.
5. **Pelton:** $V = \sqrt{2gH}$, best at $U = \dfrac V2$, $P = 2\rho Q(V - U)U$.
6. **Operating point:** pump curve = pipe curve.
7. **Affinity:** $Q \propto N$, $H \propto N^2$, $P \propto N^3$.
8. **Cavitation:** the NPSH that the place gives must be more than the pump needs.
9. **Shape:** $N_s = \dfrac{N\sqrt Q}{H^{3/4}}$. Low is centrifugal, high is axial.

**The traps:**

1. **Multiplying by $\eta$ for a pump.** Then the motor is too small, and it burns.
2. **Putting rpm where $\omega$ belongs.** Change it to rad/s first.
3. **Measuring the head only as the height of the tank.** Friction in the pipe is part of the head.
4. **Using the affinity laws when the pipe has a static height.** They give a new **curve** for the pump. The operating point is still where that curve meets the pipe's curve.
5. **Raising the pump to make it easy to repair**, and forgetting NPSH.

## Check your understanding
<!-- bite: 63035fe4-da34-448c-870f-7383f4b8da68 -->

1. <!-- q: mcq id="a570fdf1" -->
   A stream falls 400 m down a mountain, but it carries little water. Which turbine fits?

   - [x] Pelton
   - [ ] Francis
   - [ ] Kaplan

   <details><summary>Answer</summary>

   Pelton. It is made for a very high head and a small flow. A Kaplan turbine is for the opposite.

   </details>

2. <!-- q: gap id="0f2fad21" answers="square;cube" -->
   When the speed of a pump changes, its head goes with the ___ of the speed, and its power with the ___.

   <details><summary>Answer</summary>

   Square, cube. The flow goes with the speed itself.

   </details>

3. <!-- q: mcq id="cfb9eab9" -->
   A pump that has worked quietly for years now rattles as if it were full of stones, and it stands on a hot roof high above its tank. What is the most likely reason?

   - [ ] The motor is too strong
   - [x] The water boils at the eye of the impeller
   - [ ] The specific speed has changed
   - [ ] The volute is too wide

   <details><summary>Answer</summary>

   Cavitation. The height lowers the pressure at the eye, and hot water boils more easily. The bubbles collapse and make the noise.

   </details>

4. <!-- q: open id="e8ce8dbb" -->
   What does the volute of a centrifugal pump do?

   <details><summary>Answer</summary>

   It collects the water that leaves the impeller all round. It gets wider along the way, so the water slows down, and by Bernoulli its speed turns into pressure.

   </details>

5. <!-- q: open id="a9784638" -->
   What is the difference between an impulse turbine and a reaction turbine? Name one of each.

   <details><summary>Answer</summary>

   In an impulse turbine the pressure falls before the wheel, and only the speed of the jet pushes the cups, in open air: a Pelton wheel. In a reaction turbine the pressure also falls between the blades, so it must run full of water: a Francis or a Kaplan turbine.

   </details>

## Check your understanding: worked problems
<!-- bite: 3b0be5de-c76c-43d5-ade5-0ee2c31ca25e -->

1. <!-- q: exact id="800a8849" answer="9810" -->
   A pump lifts 0.04 m³/s of water through a total head of 20 m. Its efficiency is 80%. Find its shaft power in watts. ($\rho g = 9810$ N/m³)

   <details><summary>Answer</summary>

   **What we want:** $P_{\text{shaft}} = ?$

   $$\begin{aligned}
   P_w &= \rho g Q H &&\text{put the values in} \\
   P_w &= 9810 \times 0.04 \times 20 &&\text{multiply the first two} \\
   P_w &= 392.4 \times 20 &&\text{multiply} \\
   P_w &= 7848 \text{ W}
   \end{aligned}$$

   $$\begin{aligned}
   P_{\text{shaft}} &= \dfrac{P_w}{\eta} &&\text{put the values in} \\
   P_{\text{shaft}} &= \dfrac{7848}{0.8} &&\text{divide} \\
   P_{\text{shaft}} &= \mathbf{9810 \text{ W}}
   \end{aligned}$$

   </details>

2. <!-- q: exact id="22fae023" answer="30.581" sigfigs="2" -->
   The edge of an impeller moves at 20 m/s, and the water leaves with $V_t = 15$ m/s along the turning. It comes in without turning. Find the ideal head in metres. ($g = 9.81$ m/s²)

   <details><summary>Answer</summary>

   **What we want:** $H = ?$

   $$\begin{aligned}
   H &= \dfrac{U V_t}{g} &&\text{put the values in} \\
   H &= \dfrac{20 \times 15}{9.81} &&\text{multiply on top} \\
   H &= \dfrac{300}{9.81} &&\text{divide} \\
   H &= \mathbf{30.6 \text{ m}}
   \end{aligned}$$

   </details>

3. <!-- q: exact id="d65cb14a" answer="0.03" -->
   A pump has the curve $H = 50 - 20{,}000\,Q^2$. Its pipe asks for $H = 14 + 20{,}000\,Q^2$ ($H$ in metres, $Q$ in m³/s). At which flow does it work?

   <details><summary>Answer</summary>

   **What we want:** $Q = ?$

   $$\begin{aligned}
   H_{\text{pump}} &= H_{\text{pipe}} &&\text{put the curves in} \\
   50 - 20{,}000\,Q^2 &= 14 + 20{,}000\,Q^2 &&\text{add $20{,}000\,Q^2$ to both sides} \\
   50 &= 14 + 40{,}000\,Q^2 &&\text{take 14 from both sides} \\
   36 &= 40{,}000\,Q^2 &&\text{divide both sides by $40{,}000$} \\
   0.0009 &= Q^2 &&\text{take the square root} \\
   \mathbf{0.03 \text{ m}^3\text{/s}} &= Q
   \end{aligned}$$

   </details>

4. <!-- q: exact id="7a8e9e68" answer="1.25" -->
   A fan takes 10 kW at full speed. What does it take at half speed, in kW?

   <details><summary>Answer</summary>

   **What we want:** $P_2 = ?$

   $$\begin{aligned}
   P_2 &= k^3 P_1 &&\text{put the values in} \\
   P_2 &= 0.5^3 \times 10 &&\text{cube} \\
   P_2 &= 0.125 \times 10 &&\text{multiply} \\
   P_2 &= \mathbf{1.25 \text{ kW}}
   \end{aligned}$$

   </details>

5. <!-- q: exact id="80406571" answer="4.4" -->
   The air and the vapour pressure together leave a pump 9.9 m of head to use. The pump stands 5 m above the water, and friction in the suction pipe takes 0.5 m. Find the NPSH that the place gives, in metres.

   <details><summary>Answer</summary>

   **What we want:** $\text{NPSH} = ?$

   $$\begin{aligned}
   \text{NPSH} &= \dfrac{p_{\text{atm}} - p_v}{\rho g} - z - h_f &&\text{put the values in} \\
   \text{NPSH} &= 9.9 - 5 - 0.5 &&\text{take away 5} \\
   \text{NPSH} &= 4.9 - 0.5 &&\text{subtract} \\
   \text{NPSH} &= \mathbf{4.4 \text{ m}}
   \end{aligned}$$

   </details>

## Flashcards
<!-- bite: 7c10dffb-0d3d-41a2-a01f-4cd6bb7c93e1 -->

1. <!-- card: id="579f698d" --> What is turbomachinery?

   <details><summary>Answer</summary>

   The machines that exchange energy between a moving fluid and a turning wheel with blades.

   </details>

2. <!-- card: id="d5f1ffa3" --> Write Euler's turbomachine equation.

   <details><summary>Answer</summary>

   $H = \dfrac{U_2V_{t2} - U_1V_{t1}}{g}$.

   </details>

3. <!-- card: id="2166c098" --> At which cup speed does a Pelton wheel take the most power?

   <details><summary>Answer</summary>

   At half the speed of the jet, $U = \dfrac V2$.

   </details>

4. <!-- card: id="db878300" --> What is cavitation?

   <details><summary>Answer</summary>

   The pressure falls below the vapour pressure, bubbles form, and then collapse and damage the metal.

   </details>

5. <!-- card: id="501f9e40" --> What is the operating point of a pump?

   <details><summary>Answer</summary>

   The flow and head at which the pump's curve crosses the curve of the pipe.

   </details>

## Practice — independent task
<!-- bite: ca141c44-a9cb-42a9-8f1d-70caf5cbe70b -->

Design the edge of an impeller. A block of flats needs 0.015 m³/s at a head of 20 m, with a motor of 1,450 rpm.

1. Work out $N_s$. Which kind of wheel is it?
2. Take $\beta = 30°$ and $V_r = 3$ m/s. Losses will eat some of the head, so aim for an ideal head of 26 m. Find $U$. (You get $U^2 - 5.2\,U = 26 \times 9.81$, so use the formula for quadratic equations, or try values.)
3. Find the radius of the wheel, and the width $b$ at its edge.
4. The pump will stand 3 m above the ground tank, with 0.8 m of friction in the suction pipe. What NPSH does the place give at 30 °C?

**Done when:** you have $N_s$, a radius, a width and an NPSH, with units. (Check: $N_s$ is about 19, so centrifugal; $U$ is about 18.8 m/s, $r$ about 0.12 m, $b$ about 6 mm, and the NPSH about 6.1 m.)

## Before moving on
<!-- bite: 78816d99-5837-4eb9-91d9-4cb425e49d84 -->

You are done when you can, with the lesson closed:

- [ ] Find the shaft power of a pump and of a turbine.
- [ ] Draw a velocity triangle, and use Euler's equation.
- [ ] Find an operating point, and use the affinity laws.
- [ ] Explain cavitation, and check NPSH.

We spoke of water that leaves the blade, and of wakes behind a tank. But water is clear, and air is invisible. How does anybody know? **Next:** [[fluid-mechanics/15-hydropower-systems|Hydropower Systems]] puts a turbine under a dam. To learn how we see a flow, go to [[fluid-mechanics/16-seeing-flow|Seeing Flow]].

## Related
<!-- bite: a69b31cb-01d0-4918-a8e1-759b05baf7fb -->

- [[thermodynamics/16-gas-turbine-cycles|Gas Turbine Cycles]] and [[thermodynamics/15-steam-power-cycles|Steam Power Cycles]]: where hot gas and steam turn the wheel
- [[energy-engineering/index|Energy Engineering]]: turbines in the power system

## About this lesson
<!-- bite: dc4be158-0c28-45a5-8082-d4b26d62f444 -->

**Level:** Intermediate. **Covers:** pumps and turbines, head, water power and efficiency, velocity triangles, Euler's turbomachine equation, the Pelton wheel, impulse and reaction turbines, specific speed, pump and pipe curves, the affinity laws, cavitation and NPSH, and the steps of a design. Part of the LAG-SSG 569 (Computational Thermo-fluid Mechanics) outline in the [[unilag-ccmas-systems-engineering/index|UNILAG CCMAS Systems Engineering]] course guide. The limits given for the specific speed are rough, and books differ on them. The curves and the pumps are made up. Every worked number is checked, and every picture drawn, by `scripts/diagrams/pumps_turbines.py`.
