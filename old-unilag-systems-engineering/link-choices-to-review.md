# Course Guide: Link Choices to Review

These are the judgement calls made while building the [[old-unilag-systems-engineering/index|Old UNILAG Systems Engineering]] course guide (2026-12-04 to 2026-12-05). Each one is a place where the outline was unclear, or where a topic was linked to the closest lesson rather than one that teaches it exactly. Tick each when you have checked it.

To change a link, edit the topic's path in `scripts/old-unilag-guide.py` and run `python3 scripts/old-unilag-guide.py`. Don't edit the course pages by hand, because the script rewrites them.

## 500 Level

- [ ] **SSG 549:** the failure distributions (negative exponential, normal, lognormal, Weibull, gamma) link to Systems Simulation's *Input Analysis 2*. It is the closest lesson, but it is about choosing a distribution for simulation input, not reliability.
- [ ] **SSG 524:** "Expert systems" links to AI's *History of AI 2*, which covers expert systems only as history. "Implementing an expert system" has its own Coming soon lesson.
- [ ] **SSG 521:** "Risk management" links to Planning's *Rolling Wave Planning and Reserves*.
- [ ] **SSG 515 and SSG 517:** the programme document gives the prerequisite as SSG 437 (Emerging Concepts and Technologies). That looks like a mistake in the document, but it is copied as written.
- [ ] **SSG 533, SSG 537 and SSG 523:** the level table gives 3 units, the course outline 2. The pages show 3 and note the difference.
- [ ] **SSG 542 Image Processing:** the level table calls it SSG 542, the outline SSG 512. The page uses SSG 542.
- [ ] **SSG 531 "Envelope methods"** and **SSG 521 "The PMT tool":** the outline doesn't say what these mean, so the Coming soon lessons' one-line scopes are guesses.

## 400 Level

- [ ] **SSG 435:** "N-diagrams" is read as Nyquist diagrams and links to Control Theory *Nyquist 1*.
- [ ] **SSG 431:** "Advanced techniques" links to Continuum Mechanics *Computational Methods and FEM*.
- [ ] **GEG 411:** Adobe Acrobat, Adobe Illustrator and Macromedia all link to the Computer Graphics *Adobe Graphics Packages* lesson (Coming soon).
- [ ] **GEG 411:** "Feasibility studies" links to Engineering Economics *Capital Budgeting 2*, which has the feasibility study section.

## 300 Level

- [ ] **SSG 320:** "Leguerre's equation and applications" is read as Lagrange's equations and links to Mechatronics *Robot Dynamics*.
- [ ] **SSG 348:** "premium work comparison" is left out, because it isn't clear what it means.
- [ ] **SSG 311 and SSG 326:** the outline calls them SSG 313 and SSG 315. The pages use the level table's codes and note the outline's.
- [ ] **SSG 324:** generics and templates, iterators, late binding and standard libraries link to the C++ lessons; file I/O links to the Python lesson.

## 200 Level

- [ ] **SSG 215:** enumerations, namespaces and the .NET libraries link to the C# lessons.
- [x] **GEG 222:** theory of errors, and covariance and correlation, first linked to Mechatronics and Data Science. Resolved on 2026-12-05: they now link to maths lessons (Coming soon), along with ANOVA, the Laplace transform, the convolution theorem, the Poisson process and memoryless variables.

## 100 Level

- [ ] **GEG 113:** "Forces in beams and tables" is read as beams and **cables**.
- [ ] **GEG 117 and SSG 132:** "Rectilinear motion" links to Rigid Body Dynamics *Kinematics of a Particle* (Coming soon).
- [ ] **GEG 113, GEG 128 and SSG 141:** "Moments of inertia" and "radius of gyration" link to Statics *Moments of Inertia* (Coming soon).
