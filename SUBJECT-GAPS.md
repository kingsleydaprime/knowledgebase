# Systems Engineering Gaps

**The topics from the two UNILAG Systems Engineering course guides that nothing in the vault teaches yet, and the subjects that would teach them.**

Made on 2026-12-17 from [[unilag-ccmas-systems-engineering/index|the CCMAS guide]] (2024–26 handbook) and [[old-unilag-systems-engineering/index|the old UNILAG guide]]. A proposal to decide on, not a decision yet; the open thread is in `BUILD-PLAN.md`.

## The two kinds of gap

1. **No lesson at all.** 307 CCMAS topics are marked *not written yet*. Every old UNILAG topic already links somewhere.
2. **A lesson that is still a stub.** 227 different stub lessons sit behind *Coming soon* topics in the two guides. Their subject exists, so they need writing, not a new subject. The most are in mathematics (67), human factors (20), engineering materials (18), rigid-body dynamics (15), image processing (13), production planning (11), statics (10), reliability, FEM (9 each), SQC, manufacturing automation (8 each).

The rest of this page is about the first kind.

## Already covered by today's new subjects

- **CPE 401:** typical 8-bit and 16-bit microprocessors, memory interfacing and address decoding, I/O interfacing and bus timing → [[embedded/index|Embedded Systems]] lessons 04–09 and [[assembly/index|Assembly]] part 4 (stubs).

## New subjects (20, scaffolded 2026-12-17)

| # | Subject | Courses it serves | Topics now untaught |
|---|---|---|---|
| 1 | **Physics** | PHY 101, PHY 102, PHY 107, LAG-PHY 104 | units and dimensions; heat and gas laws; hydrostatics and Bernoulli; surface tension; oscillations, waves, sound; light, lenses, wave optics; graphs and lab work (~25) |
| 2 | **Chemistry** | CHM 101, CHM 102 | atoms, bonding, stoichiometry, gases, thermochemistry, equilibrium, acids, redox; organic chemistry (~23) |
| 3 | **Engineering Thermodynamics** | GET 206, PHY 102, LAG-SSG 572 | the four laws, pure substances, ideal gases, cycles, refrigeration and heat pumps (~10) |
| 4 | **Fluid Mechanics** | GET 205, PHY 102, LAG-SSG 569 | hydrostatics, flow measurement, dimensional analysis, 2D flow, hydropower, turbomachinery (~8) |
| 5 | **Circuit Theory** | GET 201 | magnetic circuits, network theorems, RL/RC/RLC, AC in j-notation (~5) |
| 6 | **Electrical Measurement and Instrumentation** | EEG 302, GET 201, PHY 107 | meters, multimeters, bridges, oscilloscopes, transducers and the LVDT (~8) |
| 7 | **Energy Engineering** | GET 306, LAG-SSG 359, 471, 572, 575 | energy resources and conversion, fossil, nuclear, renewables, storage; energy efficiency, buildings and HVAC; energy auditing, CUSUM (~30) |
| 8 | **Power Systems and Power Electronics** | LAG-SSG 577, 359 | lines and load flow, converters and inverters, grid codes, islanding, grid stability (~8). Pairs with the NEPA Watch build. |
| 9 | **Logistics and Supply Chains** | LAG-SSG 357, 562 | what industrial engineering is, logistics, information flow, global logistics, SCM finance, SCOR (~8) |
| 10 | **Reinforcement Learning** | LAG-SSG 453 | MDPs, bandits, Monte Carlo, TD, deep RL, policy gradients, multi-agent (8 big topics; too much for one ML section) |
| 11 | **Natural Language Processing** | LAG-SSG 563 | preprocessing, tagging and NER, n-gram models, semantics, sentiment, applications (6) |
| 12 | **MEMS** | SSG 433 | what MEMS are, actuation, thin-film fabrication, RF/optical/biomedical MEMS (5) |
| 13 | **Biomechanics** | LAG-SSG 455, 451, 556 | cells and tissues, musculoskeletal loads, muscle mechanics, biomaterials, the human arm (~7) |
| 14 | **Entrepreneurship** | ENT 211, ENT 312 | entrepreneurship theory, enterprise formation, finance, marketing, pitching, e-commerce (~16) |
| 15 | **Engineering Law** | GET 502 | common law, contracts, torts, patents and designs, company and labour law (7) |
| 16 | **Engineering Drawing and Workshop Practice** | GET 102, LAG-GET 101/102 | isometric, sectioning, sketching, sheet metal; measuring tools, hand tools, welding, machine shop (~9) |
| 17 | **Nigerian Studies** | GST 112, GST 312 | Nigerian history and nation building; peace, conflict and security (~18) |
| 18 | **Excel (Spreadsheets)** | LAG-GET, LAG-SSG 355, 356 | Excel, add-ins and Solver for OR and optimisation (tool subject, set-up lesson 01) |
| 19 | **Nonlinear Dynamics and Chaos** | LAG-SSG 553 | bifurcations, strange attractors, Poincaré and Lorenz maps, period doubling, fractals, multiscale perturbation (5) |
| 20 | **Signals and Systems** | LAG-EEG 213, EEG 213 | the analog side: system properties, convolution by hand, Fourier series, Laplace for circuits, poles and stability (added at his request; every topic linked somewhere, but DSP's one lesson could not carry it) |

## Topics that go into subjects that already exist

- **mathematics:** quadratics, binomial theorem, conic sections (MTH 101, LAG-GET); special functions, Bessel and Legendre, integral transforms (GET 210, 302); curvilinear coordinates, Gauss, Green and Stokes (GET 301, SSG 321); Hessian, Lagrange and KKT, quadratic and geometric programming (LAG-SSG 356); differential geometry (LAG-SSG 552, 6 topics); chaos and bifurcations moved to the new Nonlinear Dynamics and Chaos subject.
- **english-writing:** GST 111 (sounds, word formation, essays, public speaking) and GET 304 (communication).
- **problem-solving** or a small **Logic and Philosophy** subject: GST 212 and GST 111 logic (syllogisms, fallacies, critical thinking).
- **engineers-in-society:** GET 101 (the profession), GET 501 (community relations), LAG-SSG 554 (ethics in AI and robotics, 5 topics).
- **engineering-materials-and-the-environment:** GET 202 (phase diagrams, NDT, fractography); **statics:** GET 208 composites.
- **continuum-mechanics:** SSG 431, LAG-SSG 451 (symmetry, thermal stress, plasticity), 568.
- **rigid-body-dynamics:** LAG-SSG 457 multibody dynamics (5 topics), LAG-GET virtual work, elastic string and pendulum.
- **robotics:** SSG 415 trajectories. (LAG-SSG 561 and LAG-SSG 556 topics written 2026-12-26.)
- **control-theory:** compensators (LAG-EEG), H-infinity and intelligent control (557), digital and networked control (461).
- **machine-learning / image-processing / computer-graphics:** compression and medical imaging (573), 3D imaging (558), animation (566, 6 topics), graphics APIs (SSG 532, LAG-SSG 571).
- **operations-research, systems-simulation, statistical-quality-control, facility-planning, planning-and-scheduling:** LAG-SSG 355, 465 (AnyLogic), 467, 564, 565.
- **engineering-economics:** replacement analysis, after-tax analysis, software (LAG-GET); microeconomics (LAG-SSG 574).
- **systems-engineering:** LAG-SSG 152 (software SE, specialty engineering, systems of systems).
- **bio-inspired-computing:** PSO, TLBO, programming them (LAG-SSG 463). **devops:** cloud databases, migration, edge, multi-cloud (LAG-SSG 559).
- **mechatronics / manufacturing-systems-automation:** hydraulic accumulators, logical sensors (LAG-SSG 469). **engineering-design-and-prototyping:** SSG 203 assemblies and motion.
- **os:** GET 211. **languages/R:** GET 305. **emerging-concepts-and-technologies:** GET 307.

## Decisions (2026-12-17)

1. General studies and the 100-level sciences belong in the vault.
2. Energy Engineering is one subject in five parts (energy systems, renewables and the grid, modelling, efficiency, auditing).
3. Chaos (LAG-SSG 553) became its own subject, **Nonlinear Dynamics and Chaos**: it is applied, simulation-heavy and links to control. Differential geometry (LAG-SSG 552) stays a planned section of mathematics, as calculus of curves and surfaces.
4. All 20 new subjects are scaffolded as stubs (362 lessons, Signals and Systems added later the same day). Still open: which to write first. Suggested order by how many courses each serves: Energy Engineering, Physics, Thermodynamics, Fluid Mechanics, Circuit Theory, then the rest.
5. Done the same day: 118 stub lessons for the topics placed into existing subjects, in 25 indexes (mathematics gained a differential geometry section, `06-calculus/11-differential-geometry/`). Not stubbed: GET 211 (the existing [[os/01-what-an-os-is|What an OS Is]] covers it) and the Excel/MATLAB topics of LAG-SSG 355/356 (the Excel subject covers them). The R lesson went in as `languages/12-r/01a`, after the introduction, though letter suffixes normally mean optional.
6. Done the same day: both guide scripts re-run; every topic in both guides now links to a lesson (930 CCMAS, 865 old UNILAG).
