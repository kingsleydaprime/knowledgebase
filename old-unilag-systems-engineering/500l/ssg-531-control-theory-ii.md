---
id: 640abc81-e363-4133-bcf5-fcb03ad6cfe0
kind: guide
---

# SSG 531: Control Theory II

**This page lists every topic in SSG 531's course outline, and each topic links to the lesson that teaches it.**

Below the list, each topic has its own section: the sub-topics it is made of, each linked straight to the part of the lesson that teaches it, and the past exam questions on it with worked answers.

- **Level:** 500 Level, first semester
- **Units:** 2
- **Status:** Elective (Engineering Analysis, Mechanics and Control)

## Topics

1. [[control-theory/51-phase-plane-1|The phase plane portrait]]
2. [[control-theory/53-phase-plane-3|Linearisation of non-linear second-order systems (Lyapunov's first method)]]
3. [[control-theory/54-limit-cycles-1|Limit cycles]]
4. [[control-theory/56-lienards-equation-and-relaxation-oscillations|Relaxation oscillations]]
5. [[control-theory/56-lienards-equation-and-relaxation-oscillations|Liénard's equation]]
6. [[control-theory/60-lyapunov-stability-4|Gradient system decomposition]]
7. [[control-theory/61-absolute-stability-1|The circle criterion]]
8. [[control-theory/62-absolute-stability-2|The Popov criterion]]
9. [[control-theory/63-envelope-methods|Envelope methods]]

## The phase plane portrait

What this topic is made of, in the order the lessons teach it. *(Asked in past papers)* marks the parts the question bank has questions on.

- **[[control-theory/51-phase-plane-1#Why use the phase plane|Why use the phase plane]]**: Plotting position against velocity shows every possible motion of a second-order system in one picture.
- **[[control-theory/51-phase-plane-1#The vector field|The vector field]]**: An arrow at each point shows which way the state moves from there.
- **[[control-theory/51-phase-plane-1#The isocline method|The isocline method]]**: Isoclines are curves where the trajectories all have the same slope, used to sketch the portrait by hand.
- **[[control-theory/52-phase-plane-2#The six portraits|The six linear portraits]]**: The eigenvalues decide whether an equilibrium is a node, saddle, focus or centre, stable or unstable.
- **[[control-theory/53-phase-plane-3#What linearising around an equilibrium means|Linearising around an equilibrium]]**: Near an equilibrium a non-linear system behaves almost like a linear one, found from the Jacobian.
- **[[control-theory/53-phase-plane-3#The Jacobian|The Jacobian]]**: The Jacobian is the matrix of partial derivatives, evaluated at the equilibrium.
- **[[control-theory/53-phase-plane-3#The pendulum's two equilibria|The pendulum's two equilibria]]**: Hanging down is a stable centre or focus; standing up is a saddle.
- **[[control-theory/53-phase-plane-3#When linearisation fails: the centre|When linearisation fails]]**: If the linear part is a centre, the non-linear terms decide, so Lyapunov's first method gives no answer.

Quick checks at the end of each lesson: [[control-theory/51-phase-plane-1#Check your understanding|Phase Plane 1: Trajectories, Vector Fields and Isoclines]], [[control-theory/52-phase-plane-2#Check your understanding|Phase Plane 2: The Equilibria of Linear Systems]], [[control-theory/53-phase-plane-3#Check your understanding|Phase Plane 3: Linearising Around an Equilibrium]].

## Linearisation of non-linear second-order systems (Lyapunov's first method)

What this topic is made of, in the order the lessons teach it. *(Asked in past papers)* marks the parts the question bank has questions on.

- **[[control-theory/53-phase-plane-3#What linearising around an equilibrium means|Linearising around an equilibrium]]**: Near an equilibrium a non-linear system behaves almost like a linear one, found from the Jacobian.
- **[[control-theory/53-phase-plane-3#The Jacobian|The Jacobian]]**: The Jacobian is the matrix of partial derivatives, evaluated at the equilibrium.
- **[[control-theory/53-phase-plane-3#The pendulum's two equilibria|The pendulum's two equilibria]]**: Hanging down is a stable centre or focus; standing up is a saddle.
- **[[control-theory/53-phase-plane-3#When linearisation fails: the centre|When linearisation fails]]**: If the linear part is a centre, the non-linear terms decide, so Lyapunov's first method gives no answer.
- **[[control-theory/60-lyapunov-stability-4#What the indirect method says, in full|The indirect method in full]]**: Lyapunov's first method: the linearised system's eigenvalues decide local stability, unless one has zero real part.

Quick checks at the end of each lesson: [[control-theory/53-phase-plane-3#Check your understanding|Phase Plane 3: Linearising Around an Equilibrium]], [[control-theory/60-lyapunov-stability-4#Check your understanding|Lyapunov Stability 4: The Lyapunov Equation and the Indirect Method]].

## Limit cycles

What this topic is made of, in the order the lessons teach it. *(Asked in past papers)* marks the parts the question bank has questions on.

- **[[control-theory/54-limit-cycles-1#What a limit cycle is|What a limit cycle is]]**: A limit cycle is an isolated closed path that nearby trajectories spiral toward or away from.
- **[[control-theory/54-limit-cycles-1#Limit cycles and their three types|The three types]]**: Stable, unstable and semi-stable limit cycles.
- **[[control-theory/55-limit-cycles-2#Bendixson's criterion: no limit cycles|Bendixson's criterion]]**: If the divergence keeps one sign in a region, there is no limit cycle there.
- **[[control-theory/55-limit-cycles-2#Poincaré–Bendixson: a limit cycle exists|Poincaré–Bendixson]]**: A region that trajectories can't leave and that has no equilibrium must hold a limit cycle.
- **[[control-theory/55-limit-cycles-2#The index theorem|The index theorem]]**: Any limit cycle must circle equilibria whose indices add up to +1.

Quick checks at the end of each lesson: [[control-theory/54-limit-cycles-1#Check your understanding|Limit Cycles 1: Stable, Unstable and Semi-Stable]], [[control-theory/55-limit-cycles-2#Check your understanding|Limit Cycles 2: Proving They Exist or Don't]].

## Gradient system decomposition

What this topic is made of, in the order the lessons teach it. *(Asked in past papers)* marks the parts the question bank has questions on.

- **[[control-theory/60-lyapunov-stability-4#What the Lyapunov equation is|The Lyapunov equation]]**: $A^T P + P A = -Q$ gives a Lyapunov function for a linear system.
- **[[control-theory/60-lyapunov-stability-4#Gradient systems and gradient descent|Gradient systems]]**: A gradient system always moves downhill on a function, which then serves as its Lyapunov function.

Quick checks at the end of each lesson: [[control-theory/60-lyapunov-stability-4#Check your understanding|Lyapunov Stability 4: The Lyapunov Equation and the Indirect Method]].

## About this page

The details come from the old UNILAG B.Sc. Systems Engineering curriculum. Where one line of the outline named several topics, each one is listed on its own. The topics are listed in the order you learn them, which is not always the order of the official outline. A topic marked *not written yet* has no lesson in the vault yet. The sub-topics under each topic come from its lessons; a topic whose lesson is still *Coming soon* gets its sub-topics once the lesson is written. *(Asked in past papers)* is only shown where a question bank has a question on it.

Back to [[old-unilag-systems-engineering/index|all courses]].
