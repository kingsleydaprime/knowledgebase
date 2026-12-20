---
id: 98e2cf4c-077b-48a2-bdea-0938f403498d
---

# Space Technology

A satellite cannot be repaired after launch, every kilogram is costly to lift, and it must survive vacuum and radiation. This lesson covers orbits, rockets, satellites, space law, and the Nigerian and commercial case studies the exams ask about.

## Before you start
<!-- bite: e3a20648-914f-4d9e-999b-b71314e30e7f -->

You should have read [[emerging-concepts-and-technologies/02-lean-manufacturing|02 — Lean Manufacturing]], though this lesson does not depend on it. You need square roots and natural logarithms.

After this lesson you will be able to:

1. say how space engineering differs from engineering on Earth, and name the four mission segments and the satellite subsystems;
2. compare LEO, MEO, GEO and sun-synchronous orbits, and calculate an orbit's period or altitude;
3. use the rocket equation, and explain staging and equatorial launch sites;
4. discuss NigeriaSat, the NigComSat-1 failure, SpaceX's success and the Outer Space Treaty.

## What space technology is
<!-- bite: 28a1fe31-f66e-4e9f-bdce-e64afd9286d4 -->

**Space technology** is the engineering of systems that work in or through space: satellites, launch vehicles and the ground stations that run them. It differs from engineering on Earth in four ways.

1. **No repair after launch,** so a design error is permanent. Designs use **redundancy** and must be **fail-safe** or **fail-operational**.
2. **Tight mass and power budgets:** mass drives launch cost; power is limited by array area, batteries and eclipses.
3. **A harsh environment:** vacuum (no air to carry heat, so **thermal control** is essential), microgravity, **radiation** and big temperature swings.
4. **Long communication delays,** so spacecraft need **autonomy**: fault detection, isolation and recovery (FDIR).

## Mission segments and satellite subsystems
<!-- bite: 3da5f64e-c7d2-4cb8-8a51-d8f9e56de9f4 -->

A mission has four **segments**: the **space segment** (the spacecraft), the **ground segment** (stations and mission control), the **launch segment** and the **user segment**. The spacecraft is itself a **system of systems** of these subsystems:
<!-- bite: 62b1ac3f-bf16-491f-946e-f794cc3c92ab -->

1. **Structure and mechanisms:** the frame, deployable arrays and antennas.
2. **Electrical power:** solar arrays and batteries.
3. **Thermal control:** coatings, heaters, radiators.
4. **Attitude determination and control (ADCS):** knowing and setting which way the satellite points.
5. **Telemetry, tracking and command (TT&C):** the radio link with the ground.
6. **Command and data handling (C&DH):** the on-board computer.
7. **Propulsion:** thrusters for orbit changes and station-keeping.
8. **The payload:** transponders, cameras or instruments. The payload is why the satellite exists, and it drives the power, data and thermal design.

## Orbits
<!-- bite: 81852081-e208-4318-a9c1-b7c014ce8ef7 -->

| Orbit | Altitude | Uses | Trade-off |
|---|---|---|---|
| Low Earth orbit (LEO) | 160 to 2,000 km | Earth observation, science, the space station | sharp images and cheap launch, but drag shortens life and each pass is short |
| Medium Earth orbit (MEO) | 2,000 to 35,786 km | navigation (GPS at 20,200 km) | balances coverage against delay |
| Geostationary orbit (GEO) | 35,786 km over the equator | communications, broadcasting, weather | always above one spot, so ground dishes stay fixed, but high delay and launch cost |
| Sun-synchronous (a near-polar LEO) | about 600 to 800 km | imaging | passes over each place at the same local time, so the lighting is constant |

There is no best orbit, only the best orbit for a mission: **the mission drives the orbit, and the orbit drives the design.**

## The period of an orbit
<!-- bite: ff10ac27-168e-43f3-9235-c1dbb1fe4a19 -->

Newton's form of Kepler's third law gives the time $T$ for one circular orbit of radius $a$, measured from Earth's centre:

$$T = 2\pi\sqrt{\frac{a^3}{\mu}}$$

Here $\mu = 398{,}600$ km³/s² is Earth's gravitational parameter, and $a$ = Earth's radius + altitude. Higher orbits are slower: $T$ grows as $a^{1.5}$.

## Seeing orbit periods
<!-- bite: 686d9abd-48a1-4469-a550-8d805c7d7fdc -->

![Orbits drawn to scale around Earth, seen from above the North Pole: a low Earth orbit at 700 km with a period of 98.6 minutes hugs the planet; the GPS orbit at 20,200 km takes 12 hours; the geostationary orbit at 35,786 km takes 23.93 hours, so a satellite on it stays above one spot.](images/ec-03-orbits.svg)

## Worked example 1: a LEO period
<!-- bite: 403f23d7-1f86-49e3-ace3-b6517c8043d0 -->

**Formula.** $T = 2\pi\sqrt{a^3/\mu}$.

**What we know:** an Earth-observation satellite at 700 km altitude; Earth's mean radius is 6,371 km. **What we want:** its period.

**Put in the values:** $a = 6371 + 700 = 7071$ km. $T = 2\pi\sqrt{7071^3/398600} = \mathbf{5917}$ s, or **98.6 minutes**. It circles Earth about 14.6 times a day.

## Worked example 2: the geostationary altitude
<!-- bite: a2a5f122-cdcc-41eb-9ccc-fb6f87e916ac -->

**Formula.** Rearranged: $a = \sqrt[3]{\mu T^2/(4\pi^2)}$.

**What we know:** a geostationary satellite must turn with the Earth, once per sidereal day, $T = 86{,}164$ s. Earth's equatorial radius is 6,378 km. **What we want:** its altitude.

**Put in the values:** $a = \sqrt[3]{398600 \times 86164^2/(4\pi^2)} = \mathbf{42{,}164}$ km. Altitude = 42,164 − 6,378 = **35,786 km**. Every GEO satellite in the world sits at this one height, which is why GEO slots are scarce and allocated internationally.

## Worked example 3: the equator's boost
<!-- bite: be05ac5f-be90-4cce-8ac0-ef30d7a04ad9 -->

**Formula.** The ground's speed at latitude $\varphi$ is $v = \dfrac{2\pi R}{T}\cos\varphi$.

**What we know:** $R = 6378$ km, $T = 86{,}164$ s. **What we want:** the free eastward speed at the equator, at Cape Canaveral (28.5° N) and at the latitude of Lagos (6.5° N).

**Put in the values:** at the equator $v = 2\pi \times 6378/86164 = \mathbf{0.465}$ km/s. At Cape Canaveral $0.465\cos 28.5° = \mathbf{0.409}$ km/s; at Lagos's latitude $0.465\cos 6.5° = \mathbf{0.462}$ km/s. A launch site near the equator gets almost the full boost, and can reach GEO without a costly plane change.

## Rockets and the rocket equation
<!-- bite: 8c1e9e50-d70a-4a21-bf11-278433fb5530 -->

A rocket works by Newton's third law: it throws mass backwards, and the reaction pushes it forwards. Its thrust is $F = \dot m v_e + (p_e - p_a)A_e$, where $\dot m$ is the mass flow, $v_e$ the exhaust speed, and the second term the nozzle pressure force. Its total change of speed is given by **Tsiolkovsky's rocket equation**:

$$\Delta v = v_e \ln\frac{m_0}{m_f}$$

where $m_0$ is the starting mass and $m_f$ the mass when the fuel is spent. Because $\Delta v$ grows only with the **logarithm** of the mass ratio, big gains need huge ratios. **Staging** throws away empty tanks and engines on the way up so the remaining stages do not carry dead mass.

Propulsion can be **chemical** (solid, liquid or hybrid: high thrust, used for launch), **electric** (ion and Hall-effect thrusters: tiny thrust but very efficient, used in orbit) or **nuclear** (studied, rarely flown).

## Worked example 4: why rockets have stages
<!-- bite: 90149314-f531-44da-8cea-54826805d37e -->

**Formula.** $\Delta v = v_e \ln(m_0/m_f)$, so $m_0/m_f = e^{\Delta v/v_e}$.

**What we know:** an engine with exhaust speed $v_e = 3$ km/s. Reaching low orbit takes about 9.4 km/s once drag and gravity losses are counted. **What we want:** the $\Delta v$ from a mass ratio of 5, and the ratio a single stage would need for orbit.

**Put in the values:** $\Delta v = 3\ln 5 = \mathbf{4.83}$ km/s, only half of what is needed. For 9.4 km/s, $m_0/m_f = e^{9.4/3} = \mathbf{23}$: the rocket would have to be about 96% fuel, with tanks, engines and payload in the other 4%. That is why orbital rockets use two or more stages.

![The rocket equation: speed change against mass ratio for an exhaust speed of 3 km/s. A ratio of 5 gives 4.83 km/s; reaching orbit at 9.4 km/s needs a ratio of 23, which no single stage reaches easily.](images/ec-03-rocket.svg)

## Applications and space law
<!-- bite: a44acfc8-22c8-4232-909b-4e73098c8f00 -->

Satellites serve science (Hubble, the James Webb Space Telescope), Earth monitoring (weather, agriculture, disasters, mapping), telecommunications and broadcasting, navigation, exploration (Apollo, the Mars rovers) and defence.

The **Outer Space Treaty (1967)** is the base of space law:

1. space is free for all states to explore and use;
2. no state can claim the Moon or any other body;
3. no weapons of mass destruction in orbit;
4. states are responsible, and liable, for their space objects, including private ones.

Further treaties cover rescue of astronauts, liability, registration of objects and the Moon. **Space debris** is a growing problem; future trends include reusable launchers, space tourism, megaconstellations (thousands of small LEO satellites) and active debris removal.

## Nigeria in space
<!-- bite: ca06d510-97a2-46d3-a20e-e98b88498a0e -->

| | NigeriaSat (NASRDA) | NigComSat |
|---|---|---|
| Mission | Earth observation: environment, disasters, mapping, food security | communications: broadcasting, internet, telephony |
| Orbit | sun-synchronous LEO: sharp images, cheap launch, frequent revisits, but small coverage per pass | GEO: continuous coverage and fixed dishes, but high delay and cost |
| Key design issues | resolution against data volume; power against payload use; mass against cost | radiation, station-keeping, a design life over 15 years, very high power |

**NigComSat-1** was built and launched by China (China Great Wall Industry Corporation) in May 2007. In November 2008 its solar array failed, it lost power and it was moved out of service. Under the contract's insurance it was replaced by **NigComSat-1R**, launched in December 2011.

Challenges for Nigerian space work: funding, dependence on foreign builders and launchers, few local engineers and test facilities, changing policy, and too little commercial use of the capacity already in orbit. The China partnership gave fast access to capability but little technology transfer, and raised questions of data security and dependence. The benefits that justify the effort are trained engineers, data sovereignty, food-security monitoring, security and connectivity.

## SpaceX and commercial space
<!-- bite: b1a6703f-af55-4284-b354-1d4828c82988 -->

SpaceX made launch much cheaper through:

1. **reusable boosters:** a Falcon 9 first stage first landed in December 2015, and boosters now fly many times;
2. **vertical integration:** engines, structures and avionics made in-house;
3. **rapid iterative design:** build, test, fail, fix, fly again;
4. **private investment plus NASA contracts:** cargo and crew to the space station, and a $2.89 billion award in April 2021 to land astronauts on the Moon with Starship;
5. **a high launch rate**, which spreads fixed costs.

On 22 February 2024 the lander **Odysseus**, built by **Intuitive Machines** (mission IM-1) and launched on a SpaceX Falcon 9, made the first commercial soft landing on the Moon and the first US landing since Apollo 17 in 1972. If an exam credits it to SpaceX, give SpaceX the launch and Intuitive Machines the lander, and say so.

## Your turn: the space station's orbit
<!-- bite: 8d3e65f5-52b2-4cf1-832d-057a359a031f -->

The International Space Station flies at about 400 km. Using $\mu = 398{,}600$ km³/s² and Earth's radius 6,371 km, what is its period in minutes?

<details><summary>Check</summary>

$a = 6771$ km, $T = 2\pi\sqrt{6771^3/398600} = 5545$ s = **92.4 minutes**, about 15.6 orbits a day.

</details>

## Common pitfalls
<!-- bite: 098c67cc-e780-4b66-bdf5-1fb15afca4bf -->

1. **Using the altitude as $a$.** The orbit radius is measured from Earth's centre: add Earth's radius.
2. **Using 24 h for GEO.** The Earth turns once in 86,164 s (a sidereal day), not 86,400 s.
3. **Using log base 10 in the rocket equation.** It is the natural logarithm.
4. **Thinking GEO is best for imaging.** It is too far for sharp pictures; imaging uses low, sun-synchronous orbits.
5. **Crediting the 2024 lunar landing to SpaceX alone.** SpaceX launched it; Intuitive Machines built and flew the lander.

## Check your understanding
<!-- bite: ef24e585-1eae-4648-90ab-3d68acac22c6 -->

Try each one before you open the answer.

1. <!-- q: mcq id="220f6e9d-2b9d-45d7-9ccd-4eea4f4b6c43" -->
   Which orbit keeps a satellite above one spot on the equator?

   - [ ] Low Earth orbit
   - [ ] Sun-synchronous orbit
   - [x] Geostationary orbit
   - [ ] Medium Earth orbit

   <details><summary>Answer</summary>

   Geostationary orbit, at 35,786 km, has a period of one sidereal day.

   </details>

2. <!-- q: exact id="62418c62-b1a6-4974-bf92-d0732fd34a33" answer="4.94" sigfigs="3" -->
   An engine has exhaust speed 4.5 km/s and the stage's mass ratio is 3. What $\Delta v$ does it give, in km/s?

   <details><summary>Answer</summary>

   $4.5\ln 3 = 4.94$ km/s.

   </details>

3. <!-- q: mcq id="6dc1ae70-f4bd-4386-9010-2f4f07d52634" -->
   Which subsystem keeps a satellite pointing the right way?

   - [ ] TT&C
   - [x] ADCS
   - [ ] C&DH
   - [ ] Thermal control

   <details><summary>Answer</summary>

   Attitude determination and control (ADCS).

   </details>

4. <!-- q: mcq id="fe8ab347-94e8-4139-8121-0ee72c6b79f2" -->
   What happened to NigComSat-1?

   - [ ] It exploded at launch in 2007
   - [x] Its solar array failed in 2008, and it was replaced by NigComSat-1R in 2011
   - [ ] It is still working in GEO
   - [ ] It was built in Nigeria and launched by SpaceX

   <details><summary>Answer</summary>

   Launched in May 2007, it lost power after a solar array failure in November 2008; NigComSat-1R replaced it in December 2011.

   </details>

5. <!-- q: open id="e0e13d4f-bb5d-48bc-9758-c751e1d148ce" -->
   Give three reasons for SpaceX's success.

   <details><summary>Answer</summary>

   Any three of: reusable boosters; making its own engines and avionics; fast build-test-fix cycles; private money plus NASA contracts; a high launch rate that spreads fixed costs.

   </details>

## Before moving on
<!-- bite: 60629a11-3d77-4d38-b497-a91862175be9 -->

You can describe the space environment and a satellite's subsystems, calculate orbit periods and the geostationary height, use the rocket equation, and discuss Nigeria's satellites and SpaceX. **Next:** [[emerging-concepts-and-technologies/04-nanotechnology|04 — Nanotechnology]].

## Related
<!-- bite: e2176997-6891-4610-ae0a-819329c73f00 -->

- [[tech-careers/25-space-systems-engineer|Space Systems Engineer]]: what the job involves.
- [[emerging-concepts-and-technologies/ssg-437-question-bank|SSG 437 question bank]]: past exam questions on SpaceX, the 2024 lunar landing and NigComSat-1.
- [[emerging-concepts-and-technologies/index|Emerging Concepts and Technologies]]

## About this lesson
<!-- bite: b9ece041-b5fc-4662-92b3-3a0a8af86d3e -->

**Level:** Beginner. **Covers:** the space environment and design drivers, mission segments, satellite subsystems, orbits and orbital period, the geostationary altitude, the equator's boost, the rocket equation and staging, space law, NigeriaSat, NigComSat and SpaceX. **Sources:** the SSG 437 lecture notes on space technology fundamentals and the Nigerian space case studies, and the course's 2020/21 and 2023/24 papers; standard values of Earth's gravitational parameter and radius.
