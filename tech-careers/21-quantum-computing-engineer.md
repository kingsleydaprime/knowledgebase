---
id: b98e5826-1466-4892-bcb0-9438280ac34b
---

# Quantum Computing Engineer

**A quantum computer uses qubits instead of ordinary bits. An ordinary bit is 0 or 1; a qubit can be in a blend of both until you measure it, and qubits can be linked (entangled) so they behave as one system.**

## Before you start
<!-- bite: a8020d7e-062d-4afd-8e50-bb53e31c73ad -->

You've read [[tech-careers/16-hardware-and-chip-engineer|Hardware and Chip Engineer]].

After this lesson you will be able to:

- explain in plain words what a quantum computer is, and what it isn't;
- name the layers of the quantum stack and the jobs at each layer;
- describe a quantum software engineer's normal day;
- explain why this is a bet, and what makes the people so scarce;
- list the study it needs and what the vault covers so far.

## What a quantum computer is
<!-- bite: 5c383895-a9a1-4787-b12a-dc476928dfad -->

Quantum computers could one day do things no ordinary computer can. Very few people can build them. Is it worth betting your career on? For a few special kinds of problem, clever algorithms use these effects to get answers far faster than any ordinary computer could.

**What it isn't**: it doesn't "try every answer at once", and it won't make your laptop faster. It helps only with particular problems: simulating molecules and materials, some optimisation, and breaking some of today's encryption (Shor's algorithm). [[theory-of-computation/08-beyond-p-vs-np|Beyond P vs NP]] explains where it does and doesn't help.

## The quantum stack: the jobs
<!-- bite: 7ffdc3a6-ed37-4084-9ac8-bcd8c7288d00 -->

![The quantum computing stack: applications on top, then algorithms, software and error correction, control electronics, and the physical qubits at the bottom; each layer is a different job](images/tc-quantum-stack.svg)

1. **Qubit hardware**: physicists and engineers who build the qubits (superconducting circuits, trapped ions, light). Mostly PhDs.
2. **Control electronics**: engineers who drive the qubits with microwave pulses, colder than outer space.
3. **Software and error correction**: engineers building languages, compilers and the methods that cope with qubits' constant errors.
4. **Algorithms and applications**: finding problems where quantum helps: chemistry, materials, finance.

## Think of it like this
<!-- bite: 9b1f1d7c-cd6b-436e-aa8d-9327151c9dc3 -->

Think of AI fifteen years ago. A few labs and universities worked on neural networks; most people thought it was a curiosity. The people who learned it then were in a very strong position when it took off. But nobody could say for sure *when* it would take off, or whether it would.

Quantum today is like that: a real field with real machines, and a bet on when they'll become useful enough to change industries.

Where the picture stops working: AI ran on ordinary computers everyone already had. Quantum needs entirely new machines, which makes progress slower and the bet riskier.

## Terms used in this lesson
<!-- bite: b57a7b26-e013-4fea-8b01-6f162557a448 -->

1. **Qubit**: A qubit is the quantum version of a bit: it can be in a blend of 0 and 1 until it's measured.
2. **Superposition**: Superposition is that blended state of a qubit before measurement.
3. **Entanglement**: Entanglement is a link between qubits so that measuring one tells you about the others.
4. **Error correction**: Error correction is spreading information across many physical qubits so the computer can catch and fix the errors that constantly creep in.
5. **Post-quantum cryptography**: Post-quantum cryptography is new encryption designed to stay safe even against future quantum computers.

## 1. A normal day
<!-- bite: 3616b33a-aba9-48b4-a77e-787a2d44cb79 -->

![One normal day for a quantum software engineer: stand-up, writing a circuit, running it on a simulator, running it on real quantum hardware and comparing the noise, reading a new paper](images/tc-quantum-day.svg)

1. **9:00, stand-up.**
2. **9:30, write a quantum circuit** in Python with a library like Qiskit: a small simulation of a molecule.
3. **11:30, run it on a simulator**: the answer is right.
4. **13:00, run it on real quantum hardware** over the cloud: the answer is noisy. How much? Can error mitigation clean it up?
5. **15:00, read a new paper**: the field moves every few months.

## 1. A normal day: what it tells you
<!-- bite: 0b6c69e2-cca6-4009-bcc6-d61b24761485 -->

The job is **half engineering, half research**. Real machines are small and noisy, so much of the work is measuring, coping with errors and reading what others have found. It suits people who enjoy deep maths and don't need quick results.

## 2. Where it's heading: few people, few jobs
<!-- bite: 078b07bf-049f-4fd6-ae67-68f2cd557001 -->

**Money is flowing in**: governments and big companies (IBM, Google, Microsoft and others) are investing heavily, and McKinsey's yearly *Quantum Technology Monitor* has reported strong investment and a persistent **talent gap**: more quantum jobs than people qualified to fill them.

**But the numbers are small**: the gap is in thousands of specialist jobs worldwide, not millions. There's no official count of quantum jobs, and the big "hundreds of thousands of jobs by 2030" estimates you may see are forecasts, not counts.

## 2. Where it's heading: the bet, and a sure thing
<!-- bite: c599120b-dc60-4b6f-b7e3-ed75863000dc -->

**The bet**: if quantum computers become useful for chemistry, materials and optimisation in the next decade, the few people who can build and program them will be very valuable. If it takes much longer, those jobs stay mostly in research labs.

**A sure thing inside the bet**: **post-quantum cryptography**. Even before large quantum computers exist, governments and companies are switching their encryption to quantum-safe methods, because data stolen today could be decrypted later. That work is happening now, in ordinary security teams ([[tech-careers/12-cyber-security-engineer|lesson 12]]): [[cybersecurity/05-cryptography/04-asymmetric-encryption|asymmetric encryption]] and [[networking/12-tls-and-transport-security/index|TLS]] cover where it shows up.

## 3. What you need to know
<!-- bite: e8686aed-6f93-443f-ad04-9d95c5944938 -->

![The route to quantum computing: complex numbers, linear algebra and probability, programming and algorithms, the theory of computation, quantum computing itself (not in the vault yet), cryptography, and usually a physics, maths or computer science degree](images/tc-quantum-route.svg)

Learn them in the order the picture shows; the next part lists each one with its subject.

## 3. What you need to know, in order
<!-- bite: 53a9fd0a-44f7-459b-a893-2f462b6428eb -->

1. Maths: [[mathematics/04-linear-algebra/index|linear algebra]] (the language of quantum computing), complex numbers, and [[mathematics/05-probability-statistics/index|probability]].
2. [[programming-fundamentals/index|Programming Fundamentals]] in Python, and [[dsa/index|algorithms]].
3. [[theory-of-computation/index|Theory of Computation]], especially [[theory-of-computation/08-beyond-p-vs-np|beyond P vs NP]].
4. Quantum computing itself: qubits, gates, circuits, the main algorithms, error correction. **Not in the vault yet**; a quantum computing subject is planned.
5. [[cybersecurity/05-cryptography/index|Cryptography]], for why Shor's algorithm matters and the move to post-quantum.
6. For hardware: physics, electronics and [[hardware/06-radio-frequency|radio frequency]] engineering.

## 4. How people get in
<!-- bite: 41b3476f-5188-489e-9d6d-4488952855a4 -->

**This is the most study-heavy job in the subject.** Most quantum engineers have a degree in **physics**, **maths**, **electrical engineering** or **computer science**, and hardware and algorithm research roles usually want a **PhD**.

The more open doors:

1. **Quantum software**: software engineers with strong maths who learn quantum programming (Qiskit, Cirq) and contribute to open-source quantum projects.
2. **Control electronics**: electrical and RF engineers, whose skills transfer directly.
3. **Post-quantum security**: security engineers ([[tech-careers/12-cyber-security-engineer|lesson 12]]) moving their systems to quantum-safe encryption.

## 4. How people get in: the proof
<!-- bite: 1a203149-4922-4dce-968c-3652ea1728d1 -->

1. **Programs on real quantum hardware**: IBM and others let anyone run small circuits on real machines over the cloud for free. Implement Grover's search or a small chemistry simulation, and compare simulator and hardware results.
2. **A contribution** to an open-source quantum library (documentation counts).
3. **A clear explainer** of one quantum algorithm, with the maths, written for someone who knows linear algebra.

## 5. The Nigerian angle
<!-- bite: 80651d38-5677-4d7c-84e7-d325d384e10c -->

**No local quantum industry yet.** The machines, labs and most jobs are in the US, Europe, China, Canada, Australia and a few others.

**What's reachable from here:**

1. **Learning is free**: the textbooks, online courses and cloud access to real quantum hardware cost nothing but data.
2. **Study abroad** is the usual route into research: a master's or PhD in physics or computer science.
3. **Post-quantum cryptography** is relevant to every Nigerian bank and fintech, and it's security work you can do here.

Because this is a long bet, a sensible plan is to build a career that pays now (software, security or electrical engineering) while learning quantum on the side, and move when the field opens up.

## Common pitfalls
<!-- bite: 61655d25-d6f5-47fd-9d2c-face2db2a56b -->

1. **Believing the hype.** Quantum computers won't replace ordinary ones, and "it tries everything at once" is wrong. Learn what it actually does.
2. **Skipping linear algebra.** It's the whole language of the field. Without it, nothing makes sense.
3. **Betting everything on it.** Keep a career that pays now; add quantum on top.
4. **Ignoring post-quantum security.** It's the part of quantum that needs people today.

## Check your understanding
<!-- bite: 61bef951-58c2-45f6-a3e6-89be697f404b -->

1. <!-- q: mcq id="d85cfe29" -->
   Which statement about quantum computers is right?

   - [ ] they try every possible answer at once
   - [ ] they will make ordinary laptops much faster
   - [x] they help only with particular problems, like simulating molecules or breaking some encryption
   - [ ] they already replace ordinary computers in banks

   <details><summary>Answer</summary>

   They help only with particular problems where a clever quantum algorithm exists. "Trying everything at once" is a common myth.

   </details>

2. <!-- q: mcq id="3da0f43e" -->
   Which quantum-related work is needed in ordinary security teams today, even before large quantum computers exist?

   - [ ] building qubits
   - [x] moving systems to post-quantum cryptography
   - [ ] writing Grover's algorithm
   - [ ] cooling the machines

   <details><summary>Answer</summary>

   Moving to post-quantum cryptography: data stolen now could be decrypted later by a quantum computer, so the switch is happening already.

   </details>

## Check your understanding: more questions
<!-- bite: 328007ef-4cd1-4258-9f32-266481b62a06 -->

1. <!-- q: open id="59593fc2" -->
   Name three layers of the quantum stack and one job at each.

   <details><summary>Answer</summary>

   Any three: qubit hardware (physicists building qubits); control electronics (engineers driving qubits with microwave pulses); software and error correction (compiler and language engineers); algorithms and applications (researchers finding useful problems).

   </details>

2. <!-- q: open id="c8df0d0e" -->
   Why does this lesson compare quantum today with AI fifteen years ago, and where does the comparison break?

   <details><summary>Answer</summary>

   Both were real fields with few experts and an uncertain take-off date, so early learners could gain a lot. It breaks because AI ran on computers everyone already had; quantum needs new machines, which makes it slower and riskier.

   </details>

3. <!-- q: open id="11ef330d" -->
   What's a sensible plan for someone in Nigeria who wants to work in quantum computing?

   <details><summary>Answer</summary>

   Build a career that pays now (software, security or electrical engineering), learn quantum on the side using free courses and cloud hardware, aim for study abroad if research is the goal, and move across when the field opens up.

   </details>

## Before moving on
<!-- bite: 0350d955-6139-4950-b632-eb035b41f2d4 -->

You can explain what a quantum computer is and isn't, name the stack's layers and jobs, describe the day, explain the bet and the sure thing inside it, and list the study it needs.

**Next:** [[tech-careers/22-climate-tech-engineer|Climate Tech Engineer]]: software for the energy transition.

## About this lesson
<!-- bite: 100780b9-817f-4369-8437-eca8a831074a -->

- **Level:** beginner. Part of [[tech-careers/index|Tech Careers]].
- **Sources:** McKinsey, *Quantum Technology Monitor* (yearly; the [2025 edition](https://www.mckinsey.com/capabilities/tech-and-ai/our-insights/the-year-of-quantum-from-concept-to-reality-in-2025) reports record investment; earlier editions report a talent gap of more quantum jobs than qualified people). Checked 2026-12-09.
- **Not checked:** the exact size of the talent gap (McKinsey's talent pages didn't load, so no ratio is quoted); a "quarter of a million quantum jobs by 2030" estimate that circulates (a forecast; no checkable source found; not used). Nigerian salary figures; none quoted.
- **Pictures:** made by `scripts/diagrams/careers.py`; the normal day is an illustration, not survey data.
- **Written:** 2026-12-09. Reported, not lived.
