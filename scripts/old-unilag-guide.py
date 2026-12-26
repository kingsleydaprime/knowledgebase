"""Write the Old UNILAG Systems Engineering course guide: one `kind: guide` page per
course in old-unilag-systems-engineering/<level>l/, plus the subject index, and check
that every link points to a file that exists.

    python3 scripts/old-unilag-guide.py    # run from the vault root

COURSES below is the source of truth for the guide. To add a level, add its courses
(level=400, sem=1 or 2) in reading order, then run this and
`python3 scripts/lesson-ids.py --assign` to give the new pages ids. Existing ids are kept.

Every page follows SSG 511's contents layout (his call, 2026-12-10): under each topic, every part
(lesson `##` heading) you read, in order, each linked straight to it; see "the contents layout"
below for how the parts are picked. Sub-topic data in scripts/old_unilag_subtopics.py (where each
topic sits in its lessons, and what past papers ask) sharpens the lists for the courses that have
it. Courses in MANUAL keep the hand-made list already on their page.

The pages are generated: edit this file (or the sub-topic data) and rerun, never the pages. Topic
order in COURSES is learning order, not always the outline's order.

Each topic is ("Topic", ["subject/lesson-path"]) or ("Topic", NW) for "not written yet".
Link the first part when a topic is split across lessons. Split lumped outline lines so
each topic stands alone. A course with no outline gets outline=False (and subject=...
when a subject fits). When lessons are renumbered, update the paths here and rerun.

The topics come from sources/Systems Engineering Course Details.md (gitignored: it names
staff). Never copy staff or lecturer details into the guide.
"""
import pathlib, re, sys

ROOT = pathlib.Path.cwd()
SUBJ = "old-unilag-systems-engineering"
NW = None


AIM = "Artificial Intelligence and Mechatronics"
AEMC = "Engineering Analysis, Mechanics and Control"
IME = "Industrial and Management Engineering"

COURSES = [
  # ---------------- 100 Level, first semester ----------------
  dict(level=100, sem=1, code="GEG 113", title="Engineering Applied Mathematics I", units="3", status="Compulsory", topics=[
    ("Lines and planes in space", ["mathematics/03-geometry-trigonometry/07-analytic-geometry-3d/01-lines-and-planes"]),
    ("Spheres", ["mathematics/03-geometry-trigonometry/07-analytic-geometry-3d/03-spheres"]),
    ("Representing vectors", ["mathematics/04-linear-algebra/02-vectors/01-vectors-1"]),
    ("The resultant of several vectors", ["mathematics/04-linear-algebra/02-vectors/01-vectors-1"]),
    ("The dot and cross products", ["mathematics/04-linear-algebra/02-vectors/03-vectors-3"]),
    ("Direction cosines", ["mathematics/04-linear-algebra/02-vectors/05-direction-cosines"]),
    ("Differentiating vector functions", ["mathematics/06-calculus/07-vector-calculus/01-vector-functions"]),
    ("Newton's laws of motion", ["statics/01-forces-and-newtons-laws"]),
    ("Conditions for equilibrium of coplanar forces", ["statics/02-equilibrium-of-coplanar-forces"]),
    ("Lami's theorem", ["statics/03-lamis-theorem-and-the-polygon-of-forces"]),
    ("The polygon of forces", ["statics/03-lamis-theorem-and-the-polygon-of-forces"]),
    ("Static equilibrium of particles and rigid bodies", ["statics/04-equilibrium-of-rigid-bodies"]),
    ("Distributed forces", ["statics/05-distributed-forces"]),
    ("Centroids and centres of gravity", ["statics/06-centroids-and-centres-of-gravity"]),
    ("Moments of inertia", ["statics/07-moments-of-inertia"]),
    ("Analysis of structures and trusses", ["statics/08-trusses-and-structures"]),
    ("Forces in beams and cables", ["statics/09-beams-and-cables/01-shear-force-and-bending-moment", "statics/09-beams-and-cables/02-cables"]),
    ("Friction", ["statics/10-friction"]),
  ]),
  dict(level=100, sem=1, code="GEG 115", title="Engineering Algebra I", units="2", status="Compulsory", topics=[
    ("Operations on sets", ["mathematics/01-core/01-numbers/04-sets/01-sets"]),
    ("Propositional logic", ["mathematics/02-discrete-math/02-logic"]),
    ("Switching circuits and logic circuits", ["how-computers-work/04-logic/01-gates-from-transistors"]),
    ("Boolean algebra", ["how-computers-work/04-logic/02-boolean-algebra"]),
    ("Axiomatic set theory", ["mathematics/02-discrete-math/11-axiomatic-set-theory"]),
    ("Transfinite induction and recursion", ["mathematics/02-discrete-math/05-induction-and-recursion", "mathematics/02-discrete-math/12-ordinals-and-transfinite-induction"]),
    ("Sequences", ["mathematics/06-calculus/08-real-analysis/01-sequences-and-convergence-1"]),
    ("Monotonic sequences and convergence", ["mathematics/06-calculus/08-real-analysis/02-sequences-and-convergence-2"]),
    ("The Cauchy criterion", ["mathematics/06-calculus/08-real-analysis/02-sequences-and-convergence-2"]),
    ("Series", ["mathematics/06-calculus/08-real-analysis/03-series-and-convergence-tests-1"]),
    ("Tests for convergence", ["mathematics/06-calculus/08-real-analysis/03-series-and-convergence-tests-1", "mathematics/06-calculus/08-real-analysis/04-series-and-convergence-tests-2"]),
    ("Power series", ["mathematics/06-calculus/08-real-analysis/05-power-series-1"]),
    ("Operations on power series", ["mathematics/06-calculus/08-real-analysis/06-power-series-2"]),
  ]),
  dict(level=100, sem=1, code="GEG 117", title="Engineering Calculus I", units="2", status="Compulsory", topics=[
    ("Functions and limits", ["mathematics/06-calculus/02-calculus-1/02-limit-of-function/01-definition"]),
    ("Continuity", ["mathematics/06-calculus/02-calculus-1/04-continuity/01-definition"]),
    ("Differentiability", ["mathematics/06-calculus/02-calculus-1/06-defining-derivative/01-definition"]),
    ("Differentiating algebraic, trigonometric, exponential and logarithmic functions", ["mathematics/06-calculus/02-calculus-1/07-derivative-rules/01-rules"]),
    ("Rates of change", ["mathematics/06-calculus/02-calculus-1/08-applications/01-related-rates"]),
    ("Maximum and minimum problems", ["mathematics/06-calculus/02-calculus-1/08-applications/01-related-rates"]),
    ("The mean value theorems", ["mathematics/06-calculus/02-calculus-1/09-mean-value-theorems/01-mean-value-theorems"]),
    ("Curve sketching", ["mathematics/06-calculus/02-calculus-1/10-curve-sketching/01-curve-sketching"]),
    ("L'Hôpital's rule", ["mathematics/06-calculus/02-calculus-1/11-lhopitals-rule/01-lhopitals-rule"]),
    ("Maclaurin and Taylor series", ["mathematics/06-calculus/08-real-analysis/07-taylor-and-maclaurin-series-1", "mathematics/06-calculus/08-real-analysis/08-taylor-and-maclaurin-series-2"]),
    ("Rectilinear motion", ["rigid-body-dynamics/01-kinematics-of-a-particle/01-kinematics-of-a-particle-1"]),
  ]),
  dict(level=100, sem=1, code="MEG 111", title="Workshop Practice I", units="1", status="Compulsory", outline=False),
  dict(level=100, sem=1, code="FSC 112", title="Introductory Chemistry I", units="3", status="Compulsory", outline=False),
  dict(level=100, sem=1, code="FSC 115", title="Introductory Physics I", units="3", status="Compulsory", outline=False),
  dict(level=100, sem=1, code="GST 102", title="Philosophy, Logic and Philosophy of Science", units="2", status="Compulsory", outline=False),
  dict(level=100, sem=1, code="GST 105", title="Use of English", units="2", status="Compulsory", outline=False),
  # ---------------- 100 Level, second semester ----------------
  dict(level=100, sem=2, code="GEG 124", title="Engineering Applied Mathematics II", units="3", status="Compulsory", topics=[
    ("Kinematics of a particle", ["rigid-body-dynamics/01-kinematics-of-a-particle/01-kinematics-of-a-particle-1", "rigid-body-dynamics/01-kinematics-of-a-particle/02-kinematics-of-a-particle-2"]),
    ("Kinetics of a particle", ["rigid-body-dynamics/02-kinetics-of-a-particle/01-kinetics-of-a-particle-1", "rigid-body-dynamics/02-kinetics-of-a-particle/02-kinetics-of-a-particle-2"]),
    ("Equations of motion", ["rigid-body-dynamics/02-kinetics-of-a-particle/01-kinetics-of-a-particle-1"]),
    ("Energy and momentum methods", ["rigid-body-dynamics/03-energy-and-momentum-methods/01-energy-and-momentum-methods-1", "rigid-body-dynamics/03-energy-and-momentum-methods/02-energy-and-momentum-methods-2"]),
    ("Impulsive motion", ["rigid-body-dynamics/04-impulsive-motion"]),
    ("Systems of particles and rigid bodies", ["rigid-body-dynamics/11-systems-of-particles-and-rigid-bodies"]),
    ("Rotation of a rigid body about a fixed axis", ["rigid-body-dynamics/12-rotation-about-a-fixed-axis-and-plane-motion/01-rotation-about-a-fixed-axis"]),
    ("Plane motion of a rigid body", ["rigid-body-dynamics/12-rotation-about-a-fixed-axis-and-plane-motion/02-plane-motion-of-a-rigid-body"]),
  ], note="Each topic is taught with applications."),
  dict(level=100, sem=2, code="GEG 126", title="Engineering Algebra II", units="2", status="Compulsory", topics=[
    ("The real number system", ["mathematics/01-core/00-foundations/01-number-systems"]),
    ("The complex number system", ["mathematics/01-core/01-numbers/06-complex-numbers/01-complex-numbers"]),
    ("Complex numbers: representation and algebra", ["mathematics/01-core/01-numbers/06-complex-numbers/01-complex-numbers"]),
    ("Roots of unity", ["mathematics/01-core/01-numbers/06-complex-numbers/02-de-moivres-theorem-and-roots-of-unity"]),
    ("De Moivre's theorem and its applications", ["mathematics/01-core/01-numbers/06-complex-numbers/02-de-moivres-theorem-and-roots-of-unity"]),
    ("Systems of inequalities", ["mathematics/01-core/02-algebra/06-inequalities/01-inequalities-in-one-unknown", "mathematics/01-core/02-algebra/06-inequalities/02-systems-of-inequalities"]),
    ("Mathematical induction", ["mathematics/02-discrete-math/05-induction-and-recursion"]),
    ("Matrices and determinants", ["mathematics/04-linear-algebra/01-matrices-and-determinants/01-matrices-and-determinants"]),
    ("Basic matrix theory and algebra", ["mathematics/04-linear-algebra/01-matrices-and-determinants/01-matrices-and-determinants"]),
    ("Systems of linear equations: row reduction and echelon form", ["mathematics/04-linear-algebra/03-systems-of-linear-equations/01-gaussian-elimination"]),
    ("Applications of matrices", ["mathematics/04-linear-algebra/03-systems-of-linear-equations/01-gaussian-elimination"]),
    ("Complex functions", ["mathematics/06-calculus/09-complex-analysis/01-complex-functions"]),
    ("An introduction to linear programming", ["operations-research/03-the-geometry-of-linear-programs"]),
  ]),
  dict(level=100, sem=2, code="GEG 128", title="Engineering Calculus II", units="2", status="Compulsory", topics=[
    ("The definite integral", ["mathematics/06-calculus/03-calculus-2/01-integration-by-parts"]),
    ("The fundamental theorems of integral calculus", ["mathematics/06-calculus/03-calculus-2/01-integration-by-parts"]),
    ("Techniques of integration", ["mathematics/06-calculus/03-calculus-2/02-partial-fractions"]),
    ("Areas, volumes and arc lengths", ["mathematics/06-calculus/03-calculus-2/03-applications"]),
    ("Change of variables and special methods of integration", ["mathematics/06-calculus/03-calculus-2/04-change-of-variables-and-special-methods"]),
    ("Improper integrals", ["mathematics/06-calculus/03-calculus-2/05-improper-integrals"]),
    ("Reduction formulae", ["mathematics/06-calculus/03-calculus-2/06-reduction-formulae"]),
    ("Mean value theorems for integrals", ["mathematics/06-calculus/03-calculus-2/07-mean-value-theorems-for-integrals"]),
    ("Numerical techniques for definite integrals", ["mathematics/07-applied-and-computational/01-numerical-methods/15-numerical-integration/01-riemann-sums", "mathematics/07-applied-and-computational/01-numerical-methods/15-numerical-integration/02-quadrature-rules-1"]),
    ("Radius of gyration and moment of inertia", ["statics/07-moments-of-inertia"]),
  ]),
  dict(level=100, sem=2, code="MEG 121", title="Workshop Practice II", units="1", status="Compulsory", outline=False),
  dict(level=100, sem=2, code="PHS 121", title="Introductory Physics II", units="2", status="Compulsory", outline=False),
  dict(level=100, sem=2, code="PHS 122", title="Introductory Physics III", units="3", status="Compulsory", outline=False),
  dict(level=100, sem=2, code="PHS 123", title="Physics Practical", units="2", status="Compulsory", outline=False),
  dict(level=100, sem=2, code="GST 103", title="Nigerian Peoples and Cultures I", units="2", status="Compulsory", outline=False),
  # ---------------- service courses ----------------
  dict(level=100, sem=1, service=True, code="SSG 132", title="Engineering Mathematics for Non-Engineers I", units="2", status="Service course", topics=[
    ("Operations on sets", ["mathematics/01-core/01-numbers/04-sets/01-sets"]),
    ("Axiomatic set theory", ["mathematics/02-discrete-math/11-axiomatic-set-theory"]),
    ("Representing vectors", ["mathematics/04-linear-algebra/02-vectors/01-vectors-1"]),
    ("The resultant of several vectors", ["statics/02-equilibrium-of-coplanar-forces"]),
    ("Direction cosines", ["mathematics/04-linear-algebra/02-vectors/05-direction-cosines"]),
    ("Functions and limits", ["mathematics/06-calculus/02-calculus-1/02-limit-of-function/01-definition"]),
    ("Continuity", ["mathematics/06-calculus/02-calculus-1/04-continuity/01-definition"]),
    ("Differentiability", ["mathematics/06-calculus/02-calculus-1/06-defining-derivative/01-definition"]),
    ("Differentiating algebraic, trigonometric, exponential and logarithmic functions", ["mathematics/06-calculus/02-calculus-1/07-derivative-rules/01-rules"]),
    ("Rates of change", ["mathematics/06-calculus/02-calculus-1/08-applications/01-related-rates"]),
    ("Maximum and minimum problems", ["mathematics/06-calculus/02-calculus-1/08-applications/01-related-rates"]),
    ("The mean value theorems", ["mathematics/06-calculus/02-calculus-1/09-mean-value-theorems/01-mean-value-theorems"]),
    ("Curve sketching", ["mathematics/06-calculus/02-calculus-1/10-curve-sketching/01-curve-sketching"]),
    ("L'Hôpital's rule", ["mathematics/06-calculus/02-calculus-1/11-lhopitals-rule/01-lhopitals-rule"]),
    ("Differentiating vector functions", ["mathematics/06-calculus/07-vector-calculus/01-vector-functions"]),
    ("Maclaurin and Taylor series", ["mathematics/06-calculus/08-real-analysis/07-taylor-and-maclaurin-series-1", "mathematics/06-calculus/08-real-analysis/08-taylor-and-maclaurin-series-2"]),
    ("Conditions for equilibrium of coplanar forces", ["statics/02-equilibrium-of-coplanar-forces"]),
    ("Lami's theorem", ["statics/03-lamis-theorem-and-the-polygon-of-forces"]),
    ("The polygon of forces", ["statics/03-lamis-theorem-and-the-polygon-of-forces"]),
    ("Distributed forces", ["statics/05-distributed-forces"]),
    ("Centroids and centres of gravity", ["statics/06-centroids-and-centres-of-gravity"]),
    ("Rectilinear motion", ["rigid-body-dynamics/01-kinematics-of-a-particle/01-kinematics-of-a-particle-1"]),
  ]),
  dict(level=100, sem=2, service=True, code="SSG 141", title="Engineering Mathematics for Non-Engineers II", units="2", status="Service course", topics=[
    ("Systems of inequalities", ["mathematics/01-core/02-algebra/06-inequalities/01-inequalities-in-one-unknown", "mathematics/01-core/02-algebra/06-inequalities/02-systems-of-inequalities"]),
    ("Mathematical induction", ["mathematics/02-discrete-math/05-induction-and-recursion"]),
    ("Matrices and determinants", ["mathematics/04-linear-algebra/01-matrices-and-determinants/01-matrices-and-determinants"]),
    ("Systems of linear equations: row reduction and echelon form", ["mathematics/04-linear-algebra/03-systems-of-linear-equations/01-gaussian-elimination"]),
    ("Applications of matrices", ["mathematics/04-linear-algebra/03-systems-of-linear-equations/01-gaussian-elimination"]),
    ("The definite integral", ["mathematics/06-calculus/03-calculus-2/01-integration-by-parts"]),
    ("The fundamental theorems of integral calculus", ["mathematics/06-calculus/03-calculus-2/01-integration-by-parts"]),
    ("Techniques of integration", ["mathematics/06-calculus/03-calculus-2/02-partial-fractions"]),
    ("Areas, volumes and arc lengths", ["mathematics/06-calculus/03-calculus-2/03-applications"]),
    ("Change of variables and special methods of integration", ["mathematics/06-calculus/03-calculus-2/04-change-of-variables-and-special-methods"]),
    ("Improper integrals", ["mathematics/06-calculus/03-calculus-2/05-improper-integrals"]),
    ("Reduction formulae", ["mathematics/06-calculus/03-calculus-2/06-reduction-formulae"]),
    ("Mean value theorems for integrals", ["mathematics/06-calculus/03-calculus-2/07-mean-value-theorems-for-integrals"]),
    ("Numerical techniques for definite integrals", ["mathematics/07-applied-and-computational/01-numerical-methods/15-numerical-integration/01-riemann-sums", "mathematics/07-applied-and-computational/01-numerical-methods/15-numerical-integration/02-quadrature-rules-1"]),
    ("An introduction to linear programming", ["operations-research/03-the-geometry-of-linear-programs"]),
    ("Radius of gyration and moment of inertia", ["statics/07-moments-of-inertia"]),
  ]),
  # ---------------- 200 Level, first semester ----------------
  dict(level=200, sem=1, code="GEG 217", title="Engineering Calculus III", units="2", status="Compulsory", prereq="GEG 128 or GEG 132", topics=[
    ("Matrices", ["mathematics/04-linear-algebra/01-matrices-and-determinants/01-matrices-and-determinants"]),
    ("Linear transformations", ["mathematics/04-linear-algebra/05-linear-transformations/01-linear-transformations"]),
    ("Complex logarithmic functions", ["mathematics/06-calculus/09-complex-analysis/01-complex-functions"]),
    ("Complex exponential functions", ["mathematics/06-calculus/09-complex-analysis/01-complex-functions"]),
    ("Complex circular functions", ["mathematics/06-calculus/09-complex-analysis/01-complex-functions"]),
    ("Limits, continuity and differentiability of complex functions", ["mathematics/06-calculus/09-complex-analysis/02-the-cauchy-riemann-equations"]),
    ("The Cauchy–Riemann equations", ["mathematics/06-calculus/09-complex-analysis/02-the-cauchy-riemann-equations"]),
    ("Mapping by elementary complex functions", ["mathematics/06-calculus/09-complex-analysis/04-mapping-by-elementary-functions"]),
    ("Conformal mapping", ["mathematics/06-calculus/09-complex-analysis/05-conformal-mapping"]),
    ("Complex line integrals", ["mathematics/06-calculus/09-complex-analysis/06-complex-integration"]),
    ("Integrating functions of a complex variable", ["mathematics/06-calculus/09-complex-analysis/06-complex-integration"]),
    ("Cauchy's integral theorem", ["mathematics/06-calculus/09-complex-analysis/07-cauchys-theorem-and-integral-formula"]),
    ("Cauchy's integral formula", ["mathematics/06-calculus/09-complex-analysis/08-cauchys-integral-formula"]),
    ("Laurent series", ["mathematics/06-calculus/09-complex-analysis/09-taylor-and-laurent-series"]),
    ("The residue theorem", ["mathematics/06-calculus/09-complex-analysis/10-residue-calculus"]),
  ]),
  dict(level=200, sem=1, code="GEG 219", title="Ordinary Differential Equations", units="2", status="Compulsory", topics=[
    ("What differential equations are", ["mathematics/06-calculus/05-ode/01-what-differential-equations-are"]),
    ("Classifying ordinary differential equations", ["mathematics/06-calculus/05-ode/01-what-differential-equations-are"]),
    ("Order, degree and linearity", ["mathematics/06-calculus/05-ode/01-what-differential-equations-are"]),
    ("Types of first-order ODE and how to solve them", ["mathematics/06-calculus/05-ode/02-first-order-odes-1", "mathematics/06-calculus/05-ode/03-first-order-odes-2"]),
    ("Picard's iterative method", ["mathematics/06-calculus/05-ode/04-first-order-odes-3"]),
    ("Physical applications of first-order ODEs", ["mathematics/06-calculus/05-ode/04-first-order-odes-3"]),
    ("Linear dependence", ["mathematics/06-calculus/05-ode/05-higher-order-linear-equations"]),
    ("Theory and solutions of higher-order linear equations", ["mathematics/06-calculus/05-ode/05-higher-order-linear-equations"]),
    ("Properties of linear operators", ["mathematics/06-calculus/05-ode/05-higher-order-linear-equations"]),
    ("Constant coefficients: the method of undetermined coefficients", ["mathematics/06-calculus/05-ode/06-constant-coefficients-1"]),
    ("Constant coefficients: variation of parameters", ["mathematics/06-calculus/05-ode/07-constant-coefficients-2"]),
    ("Constant coefficients: the D-operator", ["mathematics/06-calculus/05-ode/07-constant-coefficients-2"]),
    ("Physical applications of higher-order equations", ["mathematics/06-calculus/05-ode/08-applications-of-higher-order-equations"]),
    ("Linear equations with variable coefficients", ["mathematics/06-calculus/05-ode/09-variable-coefficients-and-cauchy-euler-equations"]),
    ("Cauchy–Euler equations", ["mathematics/06-calculus/05-ode/09-variable-coefficients-and-cauchy-euler-equations"]),
    ("Systems of linear differential equations", ["mathematics/06-calculus/05-ode/10-systems-of-linear-odes"]),
    ("Series solutions", ["mathematics/06-calculus/05-ode/11-power-series-methods"]),
    ("First-order non-linear equations: autonomous, equidimensional and scale-invariant", ["mathematics/06-calculus/05-ode/12-first-order-non-linear-equations"]),
  ]),
  dict(level=200, sem=1, code="SSG 215", title="Introduction to Engineering Computing", units="2", status="Compulsory", topics=[
    ("Computer systems", ["computer-architecture/01-what-architecture-is"]),
    ("Memory organisation", ["computer-architecture/09-the-memory-hierarchy"]),
    ("Program statements", ["programming-fundamentals/04-syntax-and-the-shape-of-a-statement"]),
    ("Data types", ["programming-fundamentals/05-variables-and-types"]),
    ("Variables and constants", ["programming-fundamentals/05-variables-and-types"]),
    ("Control structures", ["programming-fundamentals/06-control-flow"]),
    ("Arrays", ["programming-fundamentals/07-collections"]),
    ("Methods", ["programming-fundamentals/08-functions"]),
    ("Classes", ["programming-fundamentals/13-objects-and-classes"]),
    ("Programming practice in C++, C# or VB.NET", ["languages/07-csharp/index"]),
    ("Namespaces", ["languages/07-csharp/01-installing-and-setting-up-csharp"]),
    ("Enumerations", ["languages/07-csharp/02-the-type-system"]),
    ("Software libraries: Windows DLLs and the .NET Framework", ["languages/07-csharp/11-the-standard-library-and-ecosystem"]),
  ]),
  dict(level=200, sem=1, code="EEG 213", title="Signals and Systems Theory", units="2", status="Compulsory", outline=False,
       subject=("signals-and-systems/index", "Signals and Systems")),
  dict(level=200, sem=1, code="EEG 211", title="Fundamentals of Electrical Engineering I", units="2", status="Compulsory", outline=False,
       subject=("hardware/index", "Hardware")),
  dict(level=200, sem=1, code="EEG 219", title="Fundamentals of Electrical Engineering I Laboratory", units="1", status="Compulsory", outline=False),
  dict(level=200, sem=1, code="CEG 211", title="Mechanics of Materials I", units="3", status="Compulsory", outline=False,
       subject=("continuum-mechanics/index", "Continuum Mechanics")),
  dict(level=200, sem=1, code="MEG 212", title="Fundamentals of Thermodynamics", units="2", status="Compulsory", outline=False),
  dict(level=200, sem=1, code="MEG 211", title="Engineering Drawing", units="2", status="Compulsory", outline=False,
       subject=("engineering-design-and-prototyping/index", "Engineering Design and Prototyping")),
  dict(level=200, sem=1, code="GST 201", title="General African Studies I", units="2", status="Compulsory", outline=False),
  # ---------------- 200 Level, second semester ----------------
  dict(level=200, sem=2, code="GEG 222", title="Introduction to Engineering Statistics", units="3", status="Compulsory", topics=[
    ("Frequency analysis", ["mathematics/05-probability-statistics/01-descriptive-statistics/01-descriptive-statistics"]),
    ("Data reduction techniques", ["mathematics/05-probability-statistics/01-descriptive-statistics/01-descriptive-statistics"]),
    ("Fundamentals of probability theory", ["mathematics/05-probability-statistics/03-probability/01-probability"]),
    ("Probability and relative frequency", ["mathematics/05-probability-statistics/03-probability/01-probability"]),
    ("Independent trials", ["mathematics/05-probability-statistics/03-probability/01-probability"]),
    ("Random events", ["mathematics/05-probability-statistics/03-probability/01-probability"]),
    ("Random variables and expectations", ["mathematics/05-probability-statistics/04-random-variables-and-distributions/01-distributions"]),
    ("Discrete and continuous distributions", ["mathematics/05-probability-statistics/04-random-variables-and-distributions/01-distributions"]),
    ("Poisson's law", ["mathematics/05-probability-statistics/04-random-variables-and-distributions/01-distributions"]),
    ("The expectation of a sum", ["mathematics/05-probability-statistics/04-random-variables-and-distributions/01-distributions"]),
    ("Variance", ["mathematics/05-probability-statistics/04-random-variables-and-distributions/01-distributions"]),
    ("Distribution and density functions", ["mathematics/05-probability-statistics/04-random-variables-and-distributions/01-distributions"]),
    ("Expectation and other moments", ["mathematics/05-probability-statistics/04-random-variables-and-distributions/01-distributions"]),
    ("Covariance and correlation", ["mathematics/05-probability-statistics/04-random-variables-and-distributions/09-covariance-and-correlation"]),
    ("The theory of errors", ["mathematics/05-probability-statistics/04-random-variables-and-distributions/11-the-theory-of-errors", "mathematics/05-probability-statistics/04-random-variables-and-distributions/12-the-theory-of-errors-2"]),
    ("The De Moivre–Laplace limit theorem", ["mathematics/05-probability-statistics/05-inference-and-estimation/01-inference"]),
    ("Estimating variance and correlation", ["mathematics/05-probability-statistics/05-inference-and-estimation/01-inference"]),
    ("Linear regression", ["mathematics/05-probability-statistics/05-inference-and-estimation/05-regression-analysis"]),
    ("Lab: introduction to R", ["languages/12-r/01-installing-and-setting-up-r", "languages/12-r/02-vectors-and-data-frames"]),
    ("Lab: exploratory data analysis, visualisation and summary statistics", ["data-science/04-exploratory-data-analysis"]),
    ("Lab: sampling from standard distributions (Bernoulli, geometric, Poisson, Gaussian, gamma)", ["languages/12-r/04-sampling-from-distributions-1"]),
    ("Lab: conditioning, convolutions and the law of large numbers in R", ["languages/12-r/06-probability-ideas-in-r-1"]),
    ("Lab: modelling real data and checking the fit with plots", ["languages/12-r/08-modelling-real-data-1"]),
    ("Lab: generic methods for sampling from univariate distributions", ["systems-simulation/23-generating-random-variates"]),
  ]),
  dict(level=200, sem=2, code="GEG 228", title="Engineers in Society", units="1", status="Compulsory", topics=[
    ("The philosophy of science", ["engineers-in-society/01-the-philosophy-of-science"]),
    ("The history of engineering and technology", ["emerging-concepts-and-technologies/01-the-history-of-technology"]),
    ("The role of engineers in nation building", ["engineers-in-society/02-engineers-in-nation-building"]),
    ("Safety in engineering and an introduction to risk analysis", ["engineering-design-and-prototyping/32-safety-and-risk"]),
  ], note="The course also has invited lectures from practising professionals."),
  dict(level=200, sem=2, code="SSG 222", title="Introduction to Systems Methodology", units="1", status="Compulsory", topics=[
    ("Systems thinking and the systems viewpoint", ["systems-engineering/01-what-systems-engineering-is"]),
    ("The role of the systems engineer", ["systems-engineering/01-what-systems-engineering-is"]),
    ("Systems in nature: the solar system and the body's systems", ["systems-engineering/03-systems-in-nature"]),
    ("System dynamics", ["systems-engineering/04-system-dynamics"]),
    ("Systems modelling: transport, education and telecoms", ["systems-engineering/10-mbse-and-modelling"]),
    ("A case study of an operational system", ["systems-engineering/12-case-study-of-an-operational-system"]),
    ("Optimality", ["operations-research/01-what-operations-research-is"]),
  ]),
  dict(level=200, sem=2, code="SSG 226", title="Introductory Numerical Methods", units="2", status="Compulsory", topics=[
    ("Solving algebraic and transcendental equations by iteration", ["mathematics/07-applied-and-computational/01-numerical-methods/04-root-finding-1", "mathematics/07-applied-and-computational/01-numerical-methods/04-root-finding-2"]),
    ("Solving systems of linear equations", ["mathematics/07-applied-and-computational/01-numerical-methods/07-linear-systems-1"]),
    ("Iterative methods", ["mathematics/07-applied-and-computational/01-numerical-methods/07-linear-systems-2"]),
    ("Ill-conditioning", ["mathematics/07-applied-and-computational/01-numerical-methods/07-linear-systems-2"]),
    ("Methods of matrix inversion", ["mathematics/07-applied-and-computational/01-numerical-methods/07-linear-systems-1"]),
    ("Finding eigenvalues numerically", ["mathematics/07-applied-and-computational/01-numerical-methods/09-eigenvalues-1", "mathematics/07-applied-and-computational/01-numerical-methods/09-eigenvalues-2"]),
    ("Finite differences", ["mathematics/07-applied-and-computational/01-numerical-methods/10-finite-difference-operators"]),
    ("Difference equations", ["mathematics/07-applied-and-computational/01-numerical-methods/11-difference-equations-1", "mathematics/07-applied-and-computational/01-numerical-methods/11-difference-equations-2"]),
    ("Interpolation", ["mathematics/07-applied-and-computational/01-numerical-methods/12-interpolation-and-approximation-1"]),
    ("Splines", ["mathematics/07-applied-and-computational/01-numerical-methods/12-interpolation-and-approximation-2"]),
    ("Numerical integration of the error function and elliptic integrals", ["mathematics/07-applied-and-computational/01-numerical-methods/15-numerical-integration/02-quadrature-rules-1"]),
  ]),
  dict(level=200, sem=2, code="SSG 227", title="Engineering Computer Graphics", units="2", status="Compulsory", topics=[
    ("Visualisation", ["computer-graphics/01-introduction-to-computer-graphics"]),
    ("Sketching", ["engineering-design-and-prototyping/09-concept-generation-2"]),
    ("CAD and 3D modelling", ["engineering-design-and-prototyping/20-cad-and-simulation"]),
    ("Part design", ["engineering-design-and-prototyping/20-cad-and-simulation"]),
    ("Assembly design", ["engineering-design-and-prototyping/20-cad-and-simulation"]),
    ("AutoCAD", ["engineering-design-and-prototyping/21-cad-packages"]),
    ("Solid Edge", ["engineering-design-and-prototyping/21-cad-packages"]),
    ("Modelling techniques", ["computer-graphics/26-geometry-and-meshes"]),
    ("Maya", ["computer-graphics/40-maya"]),
  ]),
  dict(level=200, sem=2, code="CEG 221", title="Mechanics of Materials II", units="2", status="Compulsory", outline=False,
       subject=("continuum-mechanics/index", "Continuum Mechanics")),
  dict(level=200, sem=2, code="EEG 220", title="Fundamentals of Electrical Engineering II Laboratory", units="1", status="Compulsory", outline=False),
  dict(level=200, sem=2, code="EEG 222", title="Fundamentals of Electrical Engineering II", units="2", status="Compulsory", outline=False,
       subject=("hardware/index", "Hardware")),
  # No outline in the programme document: the usual switching-and-logic topics (his call, 2026-12-17).
  dict(level=200, sem=2, code="EEG 224", title="Introduction to Switching and Logic Systems", units="2", status="Compulsory", outline=False,
       subject=("how-computers-work/index", "How Computers Work"), topics=[
    ("Number systems and binary", ["mathematics/01-core/01-numbers/01-number-bases/02-binary"]),
    ("Binary codes and data representation", ["computer-architecture/02-data-representation"]),
    ("Logic gates", ["how-computers-work/04-logic/01-gates-from-transistors"]),
    ("Boolean algebra", ["how-computers-work/04-logic/02-boolean-algebra"]),
    ("Karnaugh maps", ["how-computers-work/04-logic/03-karnaugh-maps"]),
    ("NAND and NOR as universal gates", ["how-computers-work/04-logic/04-universal-gates"]),
    ("Multiplexers and decoders", ["how-computers-work/05-combinational/01-multiplexers-and-decoders"]),
    ("Adders", ["how-computers-work/05-combinational/02-adders"]),
    ("Multipliers and comparators", ["how-computers-work/05-combinational/03-multipliers-and-comparators"]),
    ("The arithmetic logic unit", ["how-computers-work/05-combinational/04-the-alu"]),
    ("Latches and flip-flops", ["how-computers-work/06-memory/01-latches-and-flip-flops"]),
    ("Registers and counters", ["how-computers-work/06-memory/02-registers-and-counters"]),
  ]),
  dict(level=200, sem=2, code="MEG 222", title="Fundamentals of Fluid Mechanics", units="2", status="Compulsory", outline=False,
       subject=("continuum-mechanics/index", "Continuum Mechanics")),
  # ---------------- 300 Level, first semester ----------------
  dict(level=300, sem=1, code="GEG 311", title="Calculus of Several Variables", units="3", status="Compulsory", prereq="GEG 217", topics=[
    ("Limits and continuity in several variables", ["mathematics/06-calculus/04-calculus-3/01-partial-derivatives"]),
    ("Partial derivatives of first and higher orders", ["mathematics/06-calculus/04-calculus-3/01-partial-derivatives"]),
    ("Higher-order total derivatives and the gradient", ["mathematics/06-calculus/04-calculus-3/01-partial-derivatives"]),
    ("Extrema of functions of several variables", ["mathematics/06-calculus/04-calculus-3/03-optimization"]),
    ("The total differential of a function", ["mathematics/06-calculus/04-calculus-3/04-total-differentials"]),
    ("Integrating total differentials, with applications to mechanics", ["mathematics/06-calculus/04-calculus-3/04-total-differentials"]),
    ("Jacobians", ["mathematics/06-calculus/04-calculus-3/05-jacobians"]),
    ("Taylor series in several variables", ["mathematics/06-calculus/04-calculus-3/06-taylor-series-in-several-variables"]),
    ("Differentiation under the integral sign", ["mathematics/06-calculus/04-calculus-3/07-differentiation-under-the-integral-sign"]),
    ("The calculus of variations", ["mathematics/06-calculus/04-calculus-3/08-calculus-of-variations"]),
    ("Vector fields", ["mathematics/06-calculus/07-vector-calculus/02-vector-fields-divergence-and-curl"]),
    ("Divergence and curl", ["mathematics/06-calculus/07-vector-calculus/02-vector-fields-divergence-and-curl"]),
    ("Line integrals, with areas and volumes", ["mathematics/06-calculus/07-vector-calculus/03-line-integrals"]),
    ("Functions of a complex variable", ["mathematics/06-calculus/09-complex-analysis/01-complex-functions"]),
    ("The Cauchy–Riemann equations", ["mathematics/06-calculus/09-complex-analysis/02-the-cauchy-riemann-equations"]),
    ("Analytic functions", ["mathematics/06-calculus/09-complex-analysis/03-analytic-functions"]),
    ("Mapping by elementary functions", ["mathematics/06-calculus/09-complex-analysis/04-mapping-by-elementary-functions"]),
  ]),
  dict(level=300, sem=1, code="SSG 311", title="Mathematical Modelling for Artificial Intelligence Systems", units="3", status="Compulsory",
       units_note="The course outline lists this course as SSG 313.", topics=[
    ("Mathematical models", ["systems-simulation/04-modelling-1"]),
    ("Graph theory", ["mathematics/02-discrete-math/07-graph-theory"]),
    ("What artificial intelligence is", ["artificial-intelligence/01-foundations/01-what-ai-is"]),
    ("Expert systems", ["artificial-intelligence/06-logic-and-knowledge/08-implementing-expert-systems"]),
    ("Conventional search techniques", ["artificial-intelligence/02-uninformed-search/01-what-search-is"]),
    ("Heuristic search", ["artificial-intelligence/03-heuristic-search/01-heuristics-and-heuristic-search"]),
    ("Simulated annealing", ["artificial-intelligence/03-heuristic-search/10-simulated-annealing"]),
    ("Genetic algorithms", ["artificial-intelligence/03-heuristic-search/11-genetic-algorithms"]),
    ("Tabu search", ["operations-research/13-heuristics-and-metaheuristics"]),
    ("Reasoning under uncertainty", ["artificial-intelligence/08-reasoning-under-uncertainty/01-reasoning-under-uncertainty"]),
    ("Certainty factors", ["artificial-intelligence/08-reasoning-under-uncertainty/02-certainty-factors"]),
    ("Fuzzy sets", ["artificial-intelligence/08-reasoning-under-uncertainty/03-fuzzy-sets"]),
    ("Games, strategy and saddle points", ["operations-research/14-decision-analysis-and-game-theory"]),
    ("The minimax theorem", ["operations-research/14-decision-analysis-and-game-theory"]),
    ("Methods of solving games", ["operations-research/14-decision-analysis-and-game-theory"]),
    ("Two-person zero-sum games", ["operations-research/14-decision-analysis-and-game-theory"]),
    ("Utility theory", ["operations-research/14-decision-analysis-and-game-theory"]),
    ("Non-cooperative two-person games", ["operations-research/14-decision-analysis-and-game-theory"]),
    ("Nash's axioms", ["operations-research/14-decision-analysis-and-game-theory"]),
    ("The analytic hierarchy process", ["operations-research/16-the-analytic-hierarchy-process"]),
    ("Neural networks", ["machine-learning/08-deep-learning/04-neural-network-fundamentals-1"]),
    ("Ant colony algorithms", ["machine-learning/11-other-architectures/06-self-organising-systems-3"]),
  ]),
  dict(level=300, sem=1, code="SSG 317", title="Operations Research I", units="2", status="Compulsory", topics=[
    ("What operations research is", ["operations-research/01-what-operations-research-is"]),
    ("Linear programming models", ["operations-research/02-formulating-linear-programs"]),
    ("Graphical solutions", ["operations-research/03-the-geometry-of-linear-programs"]),
    ("The simplex method", ["operations-research/04-the-simplex-method"]),
    ("Primal and dual problems", ["operations-research/05-duality-and-sensitivity"]),
    ("Post-optimality analysis", ["operations-research/05-duality-and-sensitivity"]),
    ("Special algorithms", ["operations-research/06-network-models"]),
    ("Trans-shipment problems", ["operations-research/06-network-models"]),
    ("Assignment problems", ["operations-research/06-network-models"]),
    ("Maximal flow", ["operations-research/06-network-models"]),
    ("Shortest route", ["operations-research/06-network-models"]),
    ("Minimum spanning tree", ["dsa/02-data-structures/09-graphs/05-minimum-spanning-trees"]),
    ("Travelling salesman problems", ["operations-research/13-heuristics-and-metaheuristics"]),
    ("Inventory problems", ["operations-research/20-inventory-models"]),
  ]),
  dict(level=300, sem=1, code="SSG 335", title="Introductory Robotic Systems", units="2", status="Compulsory", topics=[
    ("What a robot is", ["robotics/01-what-robotics-actually-is"]),
    ("Types and classification of robots", ["robotics/01-what-robotics-actually-is"]),
    ("Uses of robots", ["robotics/01-what-robotics-actually-is"]),
    ("Robot sensors", ["robotics/02-sensors-and-perception"]),
    ("Robot drive systems", ["robotics/03-actuators-and-motion"]),
    ("Robot manufacturers", ["robotics/04-robot-manufacturers-and-kits"]),
    ("Robot assembly kits", ["robotics/04-robot-manufacturers-and-kits"]),
    ("Coordinates and transformations", ["robotics/05-rigid-body-transforms"]),
    ("The workspace", ["robotics/06-forward-kinematics-and-dh-parameters"]),
    ("The robot–computer interface", ["robotics/16-ros-and-robot-software"]),
    ("Robot programming", ["robotics/16-ros-and-robot-software"]),
  ]),
  dict(level=300, sem=1, code="SSG 336", title="Robotics Laboratory I", units="1", status="Compulsory",
       note="The lab introduces the equipment and lab safety, then runs set robotics experiments. "
            "The [[robotics/projects|Robotics projects]] are good practice alongside it."),
  dict(level=300, sem=1, code="EEG 315", title="Electronics Circuits I Laboratory", units="1", status="Compulsory", outline=False),
  dict(level=300, sem=1, code="EEG 317", title="Instrumentation and Measurement", units="2", status="Compulsory", outline=False,
       subject=("mechatronics/index", "Mechatronics")),
  dict(level=300, sem=1, code="EEG 335", title="Electronics Circuits I", units="2", status="Compulsory", outline=False,
       subject=("hardware/index", "Hardware")),
  dict(level=300, sem=1, code="MEG 311", title="Mechanical Engineering Technology", units="3", status="Compulsory", outline=False),
  dict(level=300, sem=1, code="GST 307", title="Entrepreneurship and Corporate Governance I", units="2", status="Compulsory", outline=False),
  # ---------------- 300 Level, second semester ----------------
  dict(level=300, sem=2, code="GEG 322", title="Operational Methods I", units="3", status="Compulsory", prereq="GEG 219", topics=[
    ("Boundary value problems", ["mathematics/06-calculus/06-pde/01-boundary-value-problems"]),
    ("Methods of solving partial differential equations", ["mathematics/06-calculus/06-pde/02-separation-of-variables"]),
    ("Separation of variables", ["mathematics/06-calculus/06-pde/02-separation-of-variables"]),
    ("Laplace's equation in rectangular, cylindrical and spherical coordinates", ["mathematics/06-calculus/06-pde/03-laplaces-equation"]),
    ("Maxwell's equations of electromagnetism", ["mathematics/06-calculus/06-pde/04-maxwells-equations"]),
    ("Periodic functions and Fourier series", ["mathematics/06-calculus/10-fourier-and-transforms/01-fourier-series-1"]),
    ("Dirichlet conditions", ["mathematics/06-calculus/10-fourier-and-transforms/01-fourier-series-1"]),
    ("Odd and even functions", ["mathematics/06-calculus/10-fourier-and-transforms/02-fourier-series-2"]),
    ("Half-range Fourier sine and cosine series", ["mathematics/06-calculus/10-fourier-and-transforms/02-fourier-series-2"]),
    ("Parseval's identity", ["mathematics/06-calculus/10-fourier-and-transforms/03-fourier-series-3"]),
    ("Differentiating and integrating Fourier series", ["mathematics/06-calculus/10-fourier-and-transforms/03-fourier-series-3"]),
    ("The Laplace transform and its applications", ["mathematics/06-calculus/10-fourier-and-transforms/04-the-laplace-transform"]),
    ("Classifying partial differential equations: elliptic, parabolic and hyperbolic", ["mathematics/07-applied-and-computational/01-numerical-methods/18-partial-differential-equations-1"]),
    ("The Navier–Stokes equations", ["continuum-mechanics/17-viscous-fluids-and-navier-stokes"]),
  ]),
  dict(level=300, sem=2, code="SSG 320", title="Rigid Body Dynamics", units="2", status="Compulsory", topics=[
    ("Particle dynamics: the three-dimensional projectile and moving axes", ["rigid-body-dynamics/05-particle-dynamics-and-moving-axes"]),
    ("Motion in a general electromagnetic field", ["rigid-body-dynamics/06-motion-in-an-electromagnetic-field"]),
    ("Rigid body dynamics", ["rigid-body-dynamics/07-rigid-bodies-and-the-key-theorems"]),
    ("The key theorems", ["rigid-body-dynamics/07-rigid-bodies-and-the-key-theorems"]),
    ("Moments and products of inertia", ["rigid-body-dynamics/08-moments-and-products-of-inertia"]),
    ("The inertia tensor", ["rigid-body-dynamics/09-the-inertia-tensor"]),
    ("Angular velocity and angular momentum", ["rigid-body-dynamics/10-angular-velocity-and-angular-momentum"]),
    ("Systems of particles and rigid bodies", ["rigid-body-dynamics/11-systems-of-particles-and-rigid-bodies"]),
    ("The rate of change of angular momentum", ["rigid-body-dynamics/11-systems-of-particles-and-rigid-bodies"]),
    ("Rolling", ["rigid-body-dynamics/13-rolling"]),
    ("Motion under no forces", ["rigid-body-dynamics/14-motion-under-no-forces"]),
    ("Spinning tops and gyrostats", ["rigid-body-dynamics/15-spinning-tops-and-gyrostats"]),
    ("Lagrange's equations and their applications", ["mechatronics/35-robot-dynamics"]),
  ]),
  dict(level=300, sem=2, code="SSG 321", title="Introduction to Continuum Mechanics", units="2", status="Compulsory", topics=[
    ("Vectors and tensors", ["continuum-mechanics/02-index-notation-and-tensors-1", "continuum-mechanics/02-index-notation-and-tensors-2", "continuum-mechanics/02-index-notation-and-tensors-3"]),
    ("Kinematics: describing motion and deformation", ["continuum-mechanics/08-kinematics-of-deformation"]),
    ("Internal forces, surface tractions and body forces", ["continuum-mechanics/11-stress"]),
    ("Cauchy stress", ["continuum-mechanics/11-stress"]),
    ("Principal stresses and stress invariants", ["continuum-mechanics/11-stress"]),
    ("Stresses near a surface", ["continuum-mechanics/11-stress"]),
    ("Piola–Kirchhoff stresses", ["continuum-mechanics/11-stress"]),
    ("Static equilibrium", ["continuum-mechanics/11-stress"]),
    ("Conservation of mass", ["continuum-mechanics/12-conservation-laws"]),
    ("Linear and angular momentum", ["continuum-mechanics/12-conservation-laws"]),
    ("The first and second laws of thermodynamics for continua", ["continuum-mechanics/12-conservation-laws"]),
    ("Transforming field quantities under a change of reference frame", ["continuum-mechanics/13-constitutive-models"]),
    ("Work done by stresses", ["continuum-mechanics/14-linear-elasticity"]),
    ("The principle of virtual work", ["continuum-mechanics/14-linear-elasticity"]),
    ("Conservation laws for a control volume", ["continuum-mechanics/20-conservation-laws-for-a-control-volume"]),
  ]),
  dict(level=300, sem=2, code="SSG 322", title="Control Theory I", units="2", status="Compulsory", topics=[
    ("Dynamic systems", ["control-theory/01-what-control-theory-is-1"]),
    ("Linear control systems", ["control-theory/01-what-control-theory-is-1"]),
    ("Feedback", ["control-theory/01-what-control-theory-is-1"]),
    ("Transfer functions", ["control-theory/03-modelling-1"]),
    ("Time-domain analysis", ["control-theory/19-time-response-1"]),
    ("Response of linear systems", ["control-theory/19-time-response-1"]),
    ("Stability of linear systems", ["control-theory/23-stability-1"]),
    ("Frequency-domain analysis", ["control-theory/43-frequency-response-1"]),
    ("The matrix exponential", ["control-theory/57-state-space-2"]),
    ("The Pontryagin maximum principle", ["control-theory/70-optimal-control-1"]),
    ("Discrete-time systems", ["control-theory/82-digital-control-1"]),
    ("Lyapunov methods for non-linear stability", ["control-theory/99-lyapunov-stability-1"]),
  ]),
  dict(level=300, sem=2, code="SSG 324", title="Algorithms and Data Structures", units="2", status="Compulsory", prereq="SSG 215", topics=[
    ("Flowcharts", ["programming-fundamentals/11-planning-before-you-type"]),
    ("Elementary algorithms", ["dsa/01-loops-and-what-they-cost"]),
    ("Ordered lists", ["dsa/02-data-structures/01-arrays"]),
    ("Stacks", ["dsa/02-data-structures/05-stacks-and-queues"]),
    ("Queues and deques", ["dsa/02-data-structures/05-stacks-and-queues"]),
    ("Trees", ["dsa/02-data-structures/06-trees/01-trees"]),
    ("Graphs", ["dsa/02-data-structures/09-graphs/01-what-a-graph-is"]),
    ("Sparse matrices", ["dsa/02-data-structures/11-sparse-matrices"]),
    ("Sorting", ["dsa/03-algorithms/05-sorting/02-elementary-sorts"]),
    ("Implementing data structures with objects", ["programming-fundamentals/13-objects-and-classes"]),
    ("Polymorphism", ["programming-fundamentals/13-objects-and-classes"]),
    ("Late binding", ["languages/05-cpp/07-inheritance-and-virtual-dispatch"]),
    ("Generics and templates", ["languages/05-cpp/09-templates-and-concepts"]),
    ("Code reuse and standard libraries", ["languages/05-cpp/10-the-stl-containers"]),
    ("Iterators and enumerators", ["languages/05-cpp/11-iterators-and-algorithms"]),
    ("File I/O", ["languages/06-python/15-files-and-io"]),
    ("Record formats, blocking and deblocking", ["os/09-record-formats-and-blocking"]),
    ("Applications to databases", ["databases/index"]),
    ("Applications to AI", ["artificial-intelligence/02-uninformed-search/01-what-search-is"]),
  ]),
  dict(level=300, sem=2, code="SSG 326", title="Engineering Materials and the Environment", units="2", status="Compulsory",
       units_note="The course outline lists this course as SSG 315.", topics=[
    ("The science and structure of engineering materials", ["engineering-materials-and-the-environment/01-what-engineering-materials-are"]),
    ("Uses and applications of each material", ["engineering-materials-and-the-environment/01-what-engineering-materials-are"]),
    ("Metals and alloys", ["engineering-materials-and-the-environment/02-metals-and-alloys"]),
    ("Ceramics and glasses", ["engineering-materials-and-the-environment/03-ceramics-and-glasses"]),
    ("Polymers and rubber", ["engineering-design-and-prototyping/24-materials-polymers-and-frames"]),
    ("Composites", ["engineering-materials-and-the-environment/04-composites"]),
    ("Mechanical properties: strength, toughness and stiffness", ["engineering-materials-and-the-environment/05-mechanical-properties"]),
    ("Failure analysis", ["continuum-mechanics/18-failure-and-yield"]),
    ("Chemical properties: oxidation and corrosion", ["engineering-materials-and-the-environment/06-chemical-properties-and-corrosion"]),
    ("Physical properties: density, conductivity and magnetism", ["engineering-materials-and-the-environment/07-physical-properties"]),
    ("Manufacturing methods for each material", ["engineering-design-and-prototyping/34-manufacturing-processes"]),
    ("Why and how materials are selected", ["engineering-materials-and-the-environment/08-materials-selection-1"]),
    ("Cost as a basis for selection", ["engineering-materials-and-the-environment/08-materials-selection-1"]),
    ("Setting the service requirements", ["engineering-materials-and-the-environment/08-materials-selection-1"]),
    ("Selecting for static strength, toughness and stiffness", ["engineering-materials-and-the-environment/09-materials-selection-2"]),
    ("Selecting for fatigue, creep and temperature resistance", ["engineering-materials-and-the-environment/09-materials-selection-2"]),
    ("Selecting for corrosion and wear resistance", ["engineering-materials-and-the-environment/10-materials-selection-3"]),
    ("Case studies in materials selection", ["engineering-materials-and-the-environment/11-materials-selection-case-studies"]),
    ("How the environment affects materials", ["engineering-materials-and-the-environment/12-materials-and-the-environment"]),
    ("How degrading materials affect the environment", ["engineering-materials-and-the-environment/12-materials-and-the-environment"]),
    ("Environmental safety and engineering materials", ["engineering-materials-and-the-environment/12-materials-and-the-environment"]),
    ("ISO 14000 environmental standards", ["engineering-materials-and-the-environment/13-iso-14000"]),
    ("Waste generation and handling", ["engineering-materials-and-the-environment/14-waste-management-and-recycling"]),
    ("Waste management and recycling", ["engineering-materials-and-the-environment/14-waste-management-and-recycling"]),
    ("Recycling technology and its economics", ["engineering-materials-and-the-environment/15-recycling-technology-and-its-economics"]),
    ("Genetic engineering and new materials", ["engineering-materials-and-the-environment/16-new-and-developing-materials"]),
    ("Current developments in engineering materials", ["engineering-materials-and-the-environment/16-new-and-developing-materials"]),
    ("Environmental impact assessment in Nigeria", ["engineering-materials-and-the-environment/17-environmental-impact-assessment-in-nigeria"]),
    ("The economic value of flue gas", ["engineering-materials-and-the-environment/18-flue-gas-and-carbon-dioxide"]),
  ], note="The course includes a visit to a plant that makes or processes materials from two of the four groups, with a report on the plant and its environment."),
  dict(level=300, sem=2, code="SSG 328", title="Operations Research II", units="2", status="Compulsory", topics=[
    ("Integer programming", ["operations-research/07-integer-programming"]),
    ("Dynamic programming", ["operations-research/08-dynamic-programming"]),
    ("Non-linear programming: the gradient method", ["mathematics/07-applied-and-computational/01-numerical-methods/20-numerical-optimisation-1"]),
    ("Non-linear programming: direct search", ["operations-research/10-direct-search-and-the-complex-method"]),
    ("The complex optimisation method", ["operations-research/10-direct-search-and-the-complex-method"]),
    ("Separable programming", ["operations-research/11-separable-programming"]),
    ("The sequential unconstrained minimisation technique (SUMT)", ["operations-research/12-sumt"]),
  ]),
  dict(level=300, sem=2, code="SSG 340", title="Technical Computing Laboratory", units="1", status="Compulsory", topics=[
    ("Open-source operating systems", ["os/01-what-an-os-is"]),
    ("Linux fundamentals", ["devops/01-linux/01-file-system"]),
    ("Linux commands", ["devops/01-linux/02-navigating-file-system"]),
    ("Office software such as OpenOffice", ["research/18-authoring-tools"]),
    ("The MATLAB environment", ["languages/11-matlab/01-installing-and-setting-up-matlab"]),
    ("M-files", ["languages/11-matlab/02-m-files"]),
    ("Programming in MATLAB", ["languages/11-matlab/03-programming-in-matlab"]),
    ("Visualisation in MATLAB", ["languages/11-matlab/04-visualisation"]),
    ("MATLAB toolboxes", ["languages/11-matlab/05-toolboxes"]),
    ("Connecting MATLAB to external applications", ["languages/11-matlab/06-connecting-to-external-applications"]),
    ("Symbolic mathematics", ["languages/11-matlab/07-symbolic-maths"]),
    ("HTML", ["frontend/01-foundations/00-your-first-web-page"]),
    ("JavaScript", ["frontend/01-foundations/03-javascript-basics"]),
  ]),
  dict(level=300, sem=2, code="SSG 342", title="Control Laboratory I", units="1", status="Compulsory",
       note="The lab introduces the equipment and lab safety, then runs set control-systems experiments. "
            "The [[control-theory/projects|Control Theory projects]] are good practice alongside it."),
  dict(level=300, sem=2, code="SSG 348", title="Industrial Engineering", units="2", status="Compulsory", topics=[
    ("Production systems", ["manufacturing-systems-automation/01-what-manufacturing-systems-automation-is"]),
    ("Human factors and ergonomics", ["human-factors-and-ergonomics/01-what-ergonomics-is"]),
    ("Design for manufacturing", ["engineering-design-and-prototyping/23-engineering-drawings-and-dfma"]),
    ("Lean manufacturing cells", ["emerging-concepts-and-technologies/02-lean-manufacturing"]),
    ("Maintenance management", ["reliability-engineering/08-maintenance-management"]),
    ("Basic concepts of economic analysis", ["engineering-economics/01-introduction-to-engineering-economics"]),
    ("Cost concepts", ["engineering-economics/02-cost-concepts-1"]),
    ("The time value of money", ["engineering-economics/04-time-value-of-money-1"]),
    ("Interest equations", ["engineering-economics/06-interest-factors-1"]),
    ("Amortisation", ["engineering-economics/06-interest-factors-1"]),
    ("Capitalised cost", ["engineering-economics/08-nominal-and-effective-interest"]),
    ("Present worth", ["engineering-economics/11-comparing-alternatives-1"]),
    ("Discounted cash flow analysis", ["engineering-economics/11-comparing-alternatives-1"]),
    ("Evaluating alternatives", ["engineering-economics/11-comparing-alternatives-1"]),
    ("Present worth comparisons", ["engineering-economics/11-comparing-alternatives-1"]),
    ("Annual cost comparisons", ["engineering-economics/12-comparing-alternatives-2"]),
    ("Internal rate of return", ["engineering-economics/13-comparing-alternatives-3"]),
    ("Measures of profitability", ["engineering-economics/14-comparing-alternatives-4"]),
    ("Salvage value", ["engineering-economics/15-depreciation-1"]),
    ("Depreciation", ["engineering-economics/15-depreciation-1"]),
    ("Project management", ["planning-and-scheduling/01-what-a-project-is"]),
    ("Decision support systems", ["operations-research/17-decision-support-systems"]),
  ], note="The course ends with an industrial visit."),
  # ---------------- 400 Level, first semester ----------------
  dict(level=400, sem=1, code="GEG 411", title="Technical Communications", units="1", status="Compulsory", topics=[
    ("What technical communication is", ["engineering-design-and-prototyping/37-technical-communication-and-audience-analysis"]),
    ("Audience analysis", ["engineering-design-and-prototyping/37-technical-communication-and-audience-analysis"]),
    ("The communication process", ["english-writing/28-types-and-goals-of-communication"]),
    ("The writing process", ["english-writing/26-pre-writing"]),
    ("Article review", ["research/02-reading-papers"]),
    ("Library search", ["research/03-finding-a-problem-and-literature-review"]),
    ("Using web search engines (wikis, Google Scholar and others)", ["research/03-finding-a-problem-and-literature-review"]),
    ("Ethical issues in writing", ["research/10-research-ethics-and-integrity"]),
    ("Publication types", ["research/15-paper-types-and-writing-styles"]),
    ("Essays", ["research/15-paper-types-and-writing-styles"]),
    ("Books", ["research/15-paper-types-and-writing-styles"]),
    ("Referencing styles", ["research/16-citations-referencing-and-tools"]),
    ("Referencing by discipline, plagiarism and EndNote", ["research/17-referencing-styles-plagiarism-and-endnote"]),
    ("Modern authoring tools (OpenOffice, MS Office)", ["research/18-authoring-tools"]),
    ("Reports", ["engineering-design-and-prototyping/36-technical-communication"]),
    ("Technical report writing", ["research/24-technical-reports"]),
    ("Final-year project reports", ["research/26-project-and-final-year-reports"]),
    ("Technical proposals", ["research/27-technical-proposals"]),
    ("Business emails, memos, agendas and minutes", ["english-writing/19-memos-netiquette-agendas-and-minutes"]),
    ("Presentations and public speaking", ["english-writing/30-public-speaking"]),
    ("Crisis and public communication", ["english-writing/31-crisis-and-public-communication"]),
    ("Adobe Acrobat", ["computer-graphics/39-adobe-graphics-packages"]),
    ("Adobe Illustrator", ["computer-graphics/39-adobe-graphics-packages"]),
    ("Macromedia", ["computer-graphics/39-adobe-graphics-packages"]),
    ("Feasibility studies", ["engineering-economics/36-capital-budgeting-2", "engineering-economics/44-feasibility-and-the-business-case"]),
  ]),
  dict(level=400, sem=1, code="GEG 412", title="Numerical Methods in Engineering", units="3", status="Compulsory", topics=[
    ("Errors, accuracy and stability", ["mathematics/07-applied-and-computational/01-numerical-methods/02-why-numerical-methods-2", "mathematics/07-applied-and-computational/01-numerical-methods/03-floating-point-and-error-1", "mathematics/07-applied-and-computational/01-numerical-methods/03-floating-point-and-error-2"]),
    ("Applications to non-linear equations", ["mathematics/07-applied-and-computational/01-numerical-methods/04-root-finding-1", "mathematics/07-applied-and-computational/01-numerical-methods/04-root-finding-2"]),
    ("Bisection, regula falsi, Newton and secant by hand", ["mathematics/07-applied-and-computational/01-numerical-methods/05-root-finding-by-hand"]),
    ("Fixed-point iteration and Aitken's acceleration", ["mathematics/07-applied-and-computational/01-numerical-methods/06-fixed-point-aitken-and-systems"]),
    ("Multi-variable Newton–Raphson for simultaneous non-linear equations", ["mathematics/07-applied-and-computational/01-numerical-methods/06-fixed-point-aitken-and-systems"]),
    ("Linear systems", ["mathematics/07-applied-and-computational/01-numerical-methods/07-linear-systems-1", "mathematics/07-applied-and-computational/01-numerical-methods/07-linear-systems-2"]),
    ("Gaussian elimination with partial pivoting", ["mathematics/07-applied-and-computational/01-numerical-methods/08-elimination-and-iterative-solvers"]),
    ("Iterative methods: Jacobi and Gauss–Seidel", ["mathematics/07-applied-and-computational/01-numerical-methods/08-elimination-and-iterative-solvers"]),
    ("Eigenvalues", ["mathematics/07-applied-and-computational/01-numerical-methods/09-eigenvalues-1", "mathematics/07-applied-and-computational/01-numerical-methods/09-eigenvalues-2"]),
    ("Finite difference operators", ["mathematics/07-applied-and-computational/01-numerical-methods/10-finite-difference-operators"]),
    ("Lagrange interpolation", ["mathematics/07-applied-and-computational/01-numerical-methods/12-interpolation-and-approximation-1", "mathematics/07-applied-and-computational/01-numerical-methods/13-lagrange-interpolation-by-hand"]),
    ("Newton's divided-difference interpolation", ["mathematics/07-applied-and-computational/01-numerical-methods/14-newtons-divided-difference-interpolation"]),
    ("Numerical solution of ordinary differential equations", ["mathematics/07-applied-and-computational/01-numerical-methods/16-ordinary-differential-equations-1", "mathematics/07-applied-and-computational/01-numerical-methods/17-euler-heun-and-rk4-by-hand"]),
    ("Numerical solution of partial differential equations", ["mathematics/07-applied-and-computational/01-numerical-methods/18-partial-differential-equations-1", "mathematics/07-applied-and-computational/01-numerical-methods/18-partial-differential-equations-2"]),
    ("The finite difference method", ["mathematics/07-applied-and-computational/01-numerical-methods/19-finite-differences-for-pdes-by-hand"]),
    ("The finite element method", ["mathematics/07-applied-and-computational/01-numerical-methods/18-partial-differential-equations-2"]),
  ]),
  dict(level=400, sem=1, code="GEG 413", title="Engineering Statistics", units="3", status="Compulsory", topics=[
    ("Frequency analysis", ["mathematics/05-probability-statistics/02-dispersion-and-cumulative-frequency/02-frequency-tables-by-hand"]),
    ("Data reduction techniques", ["mathematics/05-probability-statistics/01-descriptive-statistics/01-descriptive-statistics"]),
    ("Random events", ["mathematics/05-probability-statistics/03-probability/02-probability-by-hand"]),
    ("Random variables", ["mathematics/05-probability-statistics/04-random-variables-and-distributions/01-distributions"]),
    ("Distribution and density functions", ["mathematics/05-probability-statistics/04-random-variables-and-distributions/02-random-variables-by-hand"]),
    ("Expectation and other moments", ["mathematics/05-probability-statistics/04-random-variables-and-distributions/03-moment-generating-functions"]),
    ("Discrete distributions", ["mathematics/05-probability-statistics/04-random-variables-and-distributions/04-discrete-distributions-by-hand"]),
    ("The binomial distribution", ["mathematics/05-probability-statistics/04-random-variables-and-distributions/04-discrete-distributions-by-hand"]),
    ("The Poisson distribution", ["mathematics/05-probability-statistics/04-random-variables-and-distributions/04-discrete-distributions-by-hand"]),
    ("Continuous distributions", ["mathematics/05-probability-statistics/04-random-variables-and-distributions/05-continuous-distributions-by-hand"]),
    ("The normal distribution", ["mathematics/05-probability-statistics/04-random-variables-and-distributions/05-continuous-distributions-by-hand"]),
    ("The chi-square distribution", ["mathematics/05-probability-statistics/05-inference-and-estimation/02-sampling-distributions-by-hand"]),
    ("The t-distribution", ["mathematics/05-probability-statistics/05-inference-and-estimation/02-sampling-distributions-by-hand"]),
    ("The F-distribution", ["mathematics/05-probability-statistics/05-inference-and-estimation/02-sampling-distributions-by-hand"]),
    ("The multinomial distribution", ["mathematics/05-probability-statistics/04-random-variables-and-distributions/07-the-multinomial-distribution"]),
    ("The gamma distribution", ["mathematics/05-probability-statistics/04-random-variables-and-distributions/08-the-gamma-distribution"]),
    ("Joint and conditional distributions", ["mathematics/05-probability-statistics/04-random-variables-and-distributions/09-covariance-and-correlation"]),
    ("Functions of random variables", ["mathematics/05-probability-statistics/04-random-variables-and-distributions/10-functions-of-random-variables"]),
    ("Sampling theory", ["mathematics/05-probability-statistics/05-inference-and-estimation/01-inference"]),
    ("Estimating population parameters", ["mathematics/05-probability-statistics/05-inference-and-estimation/03-estimation-mle-and-bayes"]),
    ("Statistical tests", ["mathematics/05-probability-statistics/05-inference-and-estimation/04-hypothesis-tests-and-decisions"]),
    ("Decision theory: payoff tables", ["operations-research/15-payoff-tables-by-hand"]),
    ("Regression analysis", ["mathematics/05-probability-statistics/05-inference-and-estimation/05-regression-analysis"]),
    ("Analysis of variance", ["mathematics/05-probability-statistics/05-inference-and-estimation/06-analysis-of-variance"]),
  ]),
  dict(level=400, sem=1, code="SSG 411", title="Stochastic Models", units="2", status="Compulsory", topics=[
    ("Stochastic processes and their types", ["mathematics/05-probability-statistics/06-stochastic-processes/02-stochastic-processes-and-the-bernoulli-process"]),
    ("The Bernoulli process", ["mathematics/05-probability-statistics/06-stochastic-processes/02-stochastic-processes-and-the-bernoulli-process"]),
    ("Markov chains", ["mathematics/05-probability-statistics/06-stochastic-processes/01-markov-chains"]),
    ("Transition matrices and n-step probabilities", ["mathematics/05-probability-statistics/06-stochastic-processes/03-markov-chains-n-step-by-hand"]),
    ("Regular chains and the steady state", ["mathematics/05-probability-statistics/06-stochastic-processes/04-steady-state-and-regular-chains"]),
    ("Finite and infinite state chains", ["mathematics/05-probability-statistics/06-stochastic-processes/04-steady-state-and-regular-chains"]),
    ("Absorbing Markov chains", ["mathematics/05-probability-statistics/06-stochastic-processes/05-absorbing-chains"]),
    ("The Poisson process", ["mathematics/05-probability-statistics/06-stochastic-processes/06-continuous-time-stochastic-processes"]),
    ("Continuous-time stochastic processes", ["mathematics/05-probability-statistics/06-stochastic-processes/06-continuous-time-stochastic-processes"]),
    ("Memoryless random variables", ["mathematics/05-probability-statistics/06-stochastic-processes/07-memoryless-superposition-and-thinning"]),
    ("Superposition and thinning", ["mathematics/05-probability-statistics/06-stochastic-processes/07-memoryless-superposition-and-thinning"]),
    ("Chebyshev's inequality", ["mathematics/05-probability-statistics/04-random-variables-and-distributions/06-chebyshevs-inequality"]),
    ("Renewal processes", ["mathematics/05-probability-statistics/06-stochastic-processes/08-renewal-processes"]),
    ("Replacement models", ["mathematics/05-probability-statistics/06-stochastic-processes/09-replacement-models"]),
    ("General queueing systems", ["operations-research/18-queueing-theory"]),
    ("Finite-capacity queues", ["operations-research/19-finite-queues-by-hand"]),
  ]),
  dict(level=400, sem=1, code="SSG 415", title="Mechatronics and Robotic Systems", units="2",
       status=f"Elective ({IME}; {AIM})", topics=[
    ("What mechatronics is", ["mechatronics/01-what-mechatronics-is"]),
    ("Computers in system control", ["mechatronics/02-the-five-elements-of-mechatronics"]),
    ("Open-loop and closed-loop control", ["control-theory/01-what-control-theory-is-1"]),
    ("Designing and developing a simple mechatronic system", ["mechatronics/03-the-mechatronic-design-process"]),
    ("Case studies of measurement and control systems", ["mechatronics/04-examples-of-mechatronic-systems"]),
    ("Case studies of mechatronic, robotic and measurement systems", ["mechatronics/04-examples-of-mechatronic-systems"]),
    ("Measurement systems", ["mechatronics/05-sensors-and-transducers"]),
    ("Position and speed measurement", ["mechatronics/07-choosing-and-classifying-sensors"]),
    ("Temperature measurement", ["mechatronics/09-measuring-temperature"]),
    ("Vibration and acceleration measurement", ["mechatronics/10-measuring-vibration-and-acceleration"]),
    ("Pressure and flow measurement", ["mechatronics/11-measuring-pressure-and-flow"]),
    ("Stress and strain measurement", ["continuum-mechanics/09-strain-measures"]),
    ("Analysis and design of a typical sensor system", ["mechatronics/12-designing-a-sensor-system"]),
    ("Measurement uncertainty and sensitivity analysis", ["mechatronics/08-measurement-uncertainty"]),
    ("Mechanical system elements", ["mechatronics/13-mechanical-system-elements"]),
    ("Translational systems", ["mechatronics/14-translational-systems"]),
    ("Transfer functions and impulse response", ["mechatronics/15-transfer-functions"]),
    ("Rotational systems", ["mechatronics/16-rotational-systems"]),
    ("Block diagram reduction", ["mechatronics/17-block-diagram-reduction"]),
    ("Electrical systems and analogies", ["mechatronics/18-electrical-systems-and-analogies"]),
    ("Two-mass coupled systems", ["mechatronics/19-two-mass-coupled-systems"]),
    ("Boolean algebra and Karnaugh maps", ["mechatronics/20-karnaugh-maps"]),
    ("Operational amplifiers and their applications", ["control-theory/05-modelling-3"]),
    ("Analogue signal processing with amplifiers", ["mechatronics/21-analogue-signal-processing"]),
    ("Sampling rate", ["digital-signal-processing/02-sampling-and-aliasing"]),
    ("Aliasing", ["digital-signal-processing/02-sampling-and-aliasing"]),
    ("Quantisation", ["digital-signal-processing/02-sampling-and-aliasing"]),
    ("Analogue-to-digital conversion", ["hardware/02-digital-and-analog"]),
    ("Digital-to-analogue conversion", ["hardware/02-digital-and-analog"]),
    ("Counter operations", ["mechatronics/22-counters-and-timers"]),
    ("Microprocessors and microcontrollers in system control", ["hardware/04-microcontrollers"]),
    ("LabVIEW for prototyping mechatronic systems", ["mechatronics/23-labview-for-prototyping"]),
    ("Solenoids", ["mechatronics/24-solenoids-and-relays"]),
    ("Relays", ["mechatronics/24-solenoids-and-relays"]),
    ("Hydraulics", ["mechatronics/25-hydraulic-and-pneumatic-actuators"]),
    ("Pneumatics", ["mechatronics/25-hydraulic-and-pneumatic-actuators"]),
    ("Motors", ["robotics/03-actuators-and-motion"]),
    ("Smart actuators", ["mechatronics/26-smart-actuators"]),
    ("Analysis and design of a typical actuator system", ["mechatronics/27-designing-an-actuator-system"]),
    ("Supervisory control", ["mechatronics/28-supervisory-and-sequential-control"]),
    ("Sequential control", ["mechatronics/28-supervisory-and-sequential-control"]),
    ("What robotics is", ["robotics/01-what-robotics-actually-is"]),
    ("Industrial robots", ["robotics/01-what-robotics-actually-is"]),
    ("Mobile robots", ["robotics/01-what-robotics-actually-is"]),
  ]),
  dict(level=400, sem=1, code="SSG 418", title="Systems Simulation I", units="2", status="Compulsory", topics=[
    ("The scope of simulation", ["systems-simulation/01-what-simulation-is"]),
    ("Models and simulation", ["systems-simulation/04-modelling-1"]),
    ("Mathematical modelling principles", ["systems-simulation/05-modelling-2"]),
    ("Models of technical systems", ["systems-simulation/06-models-of-technical-systems"]),
    ("System dynamics", ["systems-simulation/08-system-dynamics-and-causal-loops"]),
    ("Design of simulation experiments", ["systems-simulation/09-the-simulation-study-1"]),
    ("Constructing and executing simulation models", ["systems-simulation/11-discrete-event-simulation"]),
    ("Simulating queueing systems", ["systems-simulation/12-queueing-systems-1"]),
    ("Random number generation", ["systems-simulation/18-random-numbers-1"]),
    ("Monte Carlo simulation of discrete systems", ["systems-simulation/24-monte-carlo-simulation"]),
    ("Monte Carlo simulation of continuous systems", ["systems-simulation/24-monte-carlo-simulation"]),
    ("Computer languages for simulation", ["systems-simulation/25-gpss-1"]),
    ("Building simulation models", ["systems-simulation/27-model-building-1"]),
    ("Simulating continuous systems", ["systems-simulation/47-simulating-continuous-systems"]),
    ("Continuous system simulation languages", ["systems-simulation/48-continuous-system-simulation-languages"]),
  ]),
  dict(level=400, sem=1, code="SSG 431", title="Continuum Mechanics II", units="2", status=f"Elective ({AEMC})", topics=[
    ("Index notation and the summation convention", ["continuum-mechanics/02-index-notation-and-tensors-1", "continuum-mechanics/03-index-notation-by-hand"]),
    ("Tensors, dyads and their decompositions", ["continuum-mechanics/04-dyads-components-and-decompositions"]),
    ("Invariants, eigenvalues and principal stresses", ["continuum-mechanics/05-invariants-eigenvalues-and-orthogonal-tensors"]),
    ("Orthogonal tensors and the Cayley–Hamilton theorem", ["continuum-mechanics/05-invariants-eigenvalues-and-orthogonal-tensors"]),
    ("Differentiating tensor functions (Gateaux and Fréchet)", ["continuum-mechanics/06-differentiating-tensor-functions"]),
    ("Gradient, divergence and curl of fields", ["continuum-mechanics/07-field-identities-in-index-notation"]),
    ("Kinematics: motion and the deformation gradient", ["continuum-mechanics/08-kinematics-of-deformation", "continuum-mechanics/10-kinematics-and-strain-by-hand"]),
    ("Strain measures", ["continuum-mechanics/09-strain-measures"]),
    ("Stress", ["continuum-mechanics/11-stress"]),
    ("Balance principles", ["continuum-mechanics/12-conservation-laws"]),
    ("General considerations for constitutive models", ["continuum-mechanics/13-constitutive-models"]),
    ("Thermodynamics and the dissipation inequality", ["continuum-mechanics/13-constitutive-models"]),
    ("Frame indifference", ["continuum-mechanics/13-constitutive-models"]),
    ("Linearised field equations", ["continuum-mechanics/14-linear-elasticity"]),
    ("Linear elastic solutions", ["continuum-mechanics/14-linear-elasticity"]),
    ("Constitutive models for hyperelastic materials", ["continuum-mechanics/16-finite-deformation"]),
    ("Simple boundary value problems for hyperelastic materials", ["continuum-mechanics/16-finite-deformation"]),
    ("Constitutive models for fluids", ["continuum-mechanics/17-viscous-fluids-and-navier-stokes"]),
    ("Solving simple fluid problems", ["continuum-mechanics/17-viscous-fluids-and-navier-stokes"]),
    ("Advanced techniques", ["continuum-mechanics/19-computational-methods-and-fem"]),
  ]),
  dict(level=400, sem=1, code="SSG 432", title="Statistical Quality Control", units="2", status=f"Elective ({AEMC}; {IME})", topics=[
    ("Statistical quality control in manufacturing", ["statistical-quality-control/01-what-statistical-quality-control-is"]),
    ("Modelling process quality", ["statistical-quality-control/02-modelling-process-quality"]),
    ("Designing statistical process control systems", ["statistical-quality-control/03-statistical-process-control"]),
    ("Patterns and run rules", ["statistical-quality-control/04-patterns-and-run-tests"]),
    ("Control charts", ["statistical-quality-control/05-control-charts-1", "statistical-quality-control/06-control-charts-2"]),
    ("Process capability", ["statistical-quality-control/07-process-capability"]),
    ("Acceptance sampling", ["statistical-quality-control/08-acceptance-sampling"]),
    ("Process improvement", ["statistical-quality-control/09-process-improvement"]),
    ("Quality management", ["statistical-quality-control/10-quality-management-systems"]),
    ("Six Sigma", ["statistical-quality-control/11-six-sigma"]),
    ("Lean", ["emerging-concepts-and-technologies/02-lean-manufacturing"]),
  ]),
  dict(level=400, sem=1, code="SSG 433", title="Operational Methods II", units="2", status="Elective",
       prereq="GEG 311, GEG 322", topics=[
    ("Complex numbers and the complex plane", ["mathematics/01-core/01-numbers/06-complex-numbers/01-complex-numbers"]),
    ("De Moivre's theorem and roots", ["mathematics/01-core/01-numbers/06-complex-numbers/02-de-moivres-theorem-and-roots-of-unity"]),
    ("Elementary complex functions", ["mathematics/06-calculus/09-complex-analysis/01-complex-functions"]),
    ("The Cauchy–Riemann equations", ["mathematics/06-calculus/09-complex-analysis/02-the-cauchy-riemann-equations"]),
    ("Analytic and harmonic functions", ["mathematics/06-calculus/09-complex-analysis/03-analytic-functions"]),
    ("Mapping and conformal mapping", ["mathematics/06-calculus/09-complex-analysis/04-mapping-by-elementary-functions", "mathematics/06-calculus/09-complex-analysis/05-conformal-mapping"]),
    ("Complex integration", ["mathematics/06-calculus/09-complex-analysis/06-complex-integration"]),
    ("Cauchy's theorem", ["mathematics/06-calculus/09-complex-analysis/07-cauchys-theorem-and-integral-formula"]),
    ("Cauchy's integral formula", ["mathematics/06-calculus/09-complex-analysis/08-cauchys-integral-formula"]),
    ("Taylor series", ["mathematics/06-calculus/09-complex-analysis/09-taylor-and-laurent-series"]),
    ("Laurent series", ["mathematics/06-calculus/09-complex-analysis/09-taylor-and-laurent-series"]),
    ("Residue calculus and its applications", ["mathematics/06-calculus/09-complex-analysis/10-residue-calculus"]),
    ("Properties and applications of transforms", ["mathematics/06-calculus/10-fourier-and-transforms/04-the-laplace-transform"]),
    ("The convolution theorem", ["mathematics/06-calculus/10-fourier-and-transforms/05-the-convolution-theorem"]),
    ("The Bromwich integral", ["mathematics/06-calculus/10-fourier-and-transforms/06-inverse-transforms-and-the-bromwich-integral"]),
    ("Inverse transforms", ["mathematics/06-calculus/10-fourier-and-transforms/06-inverse-transforms-and-the-bromwich-integral"]),
    ("The multiplication theorem", ["mathematics/06-calculus/10-fourier-and-transforms/07-the-multiplication-theorem"]),
    ("Multiple Fourier transforms", ["mathematics/06-calculus/10-fourier-and-transforms/08-multiple-fourier-transforms"]),
  ]),
  dict(level=400, sem=1, code="SSG 434", title="Embedded Systems Programming", units="2", status="Compulsory", topics=[
    ("Embedded systems: characteristics and components", ["embedded/01-what-embedded-systems-are"]),
    ("Microprocessors, microcontrollers, RISC and CISC", ["embedded/02-microprocessors-microcontrollers-and-single-board-computers"]),
    ("The PIC18 and the 8051", ["embedded/03-the-pic18-and-the-8051"]),
    ("Macro-assemblers", ['assembly/18-macro-assemblers']),
    ("Conditional assembly", ['assembly/19-conditional-assembly']),
    ("Linkers and loaders in creating load modules", ['embedded/11-how-code-gets-onto-the-chip', 'compilers/09-linking-and-loading', 'assembly/20-object-files-linkers-and-loaders', 'assembly/21-linker-scripts-and-the-memory-map']),
    ("Access methods for I/O devices", ["os/10-io-models"]),
    ("Programming microcontrollers: registers and ports", ["embedded/12-registers-and-memory-mapped-peripherals"]),
    ("Digital input and output, seven-segment displays", ["embedded/13-digital-input-and-output"]),
    ("Character LCDs", ["embedded/14-driving-a-character-lcd"]),
    ("Timers, counters and delays", ["embedded/15-timers-and-counters"]),
    ("Interrupts", ["embedded/17-interrupts-1"]),
    ("ADC and DAC", ["embedded/19-adc-and-dac"]),
    ("Case study: the washing-machine controller", ["embedded/22-state-machines-and-event-driven-firmware"]),
    ("Super loops and real-time operating systems", ["embedded/23-the-super-loop-and-the-rtos"]),
    ("RTOS tasks, scheduling and synchronisation", ["embedded/24-rtos-tasks-scheduling-and-queues"]),
    ("Memory on the chip", ["embedded/25-memory-on-a-small-chip"]),
    ("File structures", ["os/07-filesystems-and-storage"]),
    ("File and storage management", ["os/07-filesystems-and-storage"]),
    ("Job control languages", ["os/08-job-control-languages"]),
    ("Choosing a microcontroller and a language", ["embedded/31-choosing-a-microcontroller-and-a-language"]),
  ]),
  dict(level=400, sem=1, code="SSG 435", title="Control Systems Analysis", units="2", status=f"Elective ({AEMC}; {AIM})", topics=[
    ("Modelling physical systems", ["control-theory/03-modelling-1"]),
    ("Roots in the s-plane", ["control-theory/03-modelling-1"]),
    ("Electrical systems", ["control-theory/05-modelling-3"]),
    ("Mechanical systems", ["control-theory/07-modelling-5"]),
    ("Transfer functions of mechanical, electrical and electromechanical components", ["control-theory/08-modelling-6"]),
    ("Thermal systems", ["control-theory/11-modelling-9"]),
    ("Fluid flow systems", ["control-theory/11-modelling-9"]),
    ("Block diagrams", ["control-theory/13-block-diagrams-1"]),
    ("Characteristic equations", ["control-theory/13-block-diagrams-1"]),
    ("Signal flow graphs", ["control-theory/16-signal-flow-graphs-1"]),
    ("Performance criteria", ["control-theory/19-time-response-1"]),
    ("Stability", ["control-theory/23-stability-1"]),
    ("Steady-state error", ["control-theory/26-steady-state-error-1"]),
    ("Root locus", ["control-theory/36-root-locus-1"]),
    ("Design with lead and lag compensators", ["control-theory/40-root-locus-design-1", "control-theory/41-root-locus-design-2"]),
    ("Robust design with the root locus", ["control-theory/42-robust-design-with-the-root-locus"]),
    ("Bode plots", ["control-theory/43-frequency-response-1"]),
    ("Nyquist diagrams", ["control-theory/49-nyquist-1"]),
    ("Polar plots", ["control-theory/51-nyquist-3"]),
    ("Inverse Nyquist plots", ["control-theory/54-inverse-nyquist-plots-1"]),
    ("State-space description of control systems", ["control-theory/56-state-space-1"]),
    ("Analogue computer simulation of control systems", ["control-theory/61-analogue-computer-simulation"]),
    ("Optimal control and LQR", ["control-theory/76-optimal-control-7", "control-theory/78-lqr-1"]),
    ("Adaptive control", ["control-theory/115-adaptive-control-mrac-and-self-tuning-regulators"]),
  ]),
  dict(level=400, sem=1, code="SSG 437", title="Emerging Concepts and Technologies", units="1", status="Compulsory", topics=[
    ("The history of technology", ["emerging-concepts-and-technologies/01-the-history-of-technology"]),
    ("Industrial revolutions and systems thinking", ["emerging-concepts-and-technologies/01-the-history-of-technology"]),
    ("The founding concepts of lean manufacturing", ["emerging-concepts-and-technologies/02-lean-manufacturing"]),
    ("Lean tools: value stream mapping, takt time and kanban", ["emerging-concepts-and-technologies/02-lean-manufacturing"]),
    ("Space technology fundamentals", ["emerging-concepts-and-technologies/03-space-technology"]),
    ("Space case studies: NigeriaSat, NigComSat and SpaceX", ["emerging-concepts-and-technologies/03-space-technology"]),
    ("Nanotechnology fundamentals", ["emerging-concepts-and-technologies/04-nanotechnology"]),
    ("Nanotechnology for developing nations", ["emerging-concepts-and-technologies/04-nanotechnology"]),
    ("Integration, convergence and future trends", ["emerging-concepts-and-technologies/06-convergent-technologies"]),
    ("Additive manufacturing and PET recycling", ["emerging-concepts-and-technologies/06-convergent-technologies"]),
  ]),
  dict(level=400, sem=1, code="SSG 438", title="Bio-Inspired Computing", units="2", status=f"Elective ({AIM})", topics=[
    ("What bio-inspired computing is", ["bio-inspired-computing/01-what-bio-inspired-computing-is"]),
    ("Emergence", ["bio-inspired-computing/01-what-bio-inspired-computing-is"]),
    ("Cooperative phenomena in nature", ["bio-inspired-computing/01-what-bio-inspired-computing-is"]),
    ("Self-organisation", ["machine-learning/11-other-architectures/04-self-organising-systems-1"]),
    ("Embodiment", ["bio-inspired-computing/02-embodiment"]),
    ("Genetic algorithms", ["artificial-intelligence/03-heuristic-search/11-genetic-algorithms"]),
    ("Genetic algorithms by hand", ["artificial-intelligence/03-heuristic-search/12-genetic-algorithms-by-hand"]),
    ("Biological neural networks", ["bio-inspired-computing/03-biological-neural-networks"]),
    ("Artificial neural networks", ["machine-learning/08-deep-learning/04-neural-network-fundamentals-1"]),
    ("Backpropagation by hand", ["machine-learning/08-deep-learning/06-backpropagation-by-hand"]),
    ("Neural networks for dimensionality reduction", ["machine-learning/11-other-architectures/01-autoencoders-and-gans"]),
    ("Neural networks for clustering", ["machine-learning/11-other-architectures/05-self-organising-systems-2"]),
    ("Swarm intelligence algorithms", ["machine-learning/11-other-architectures/06-self-organising-systems-3"]),
    ("Particle swarm optimisation", ["bio-inspired-computing/07-particle-swarm-optimisation"]),
    ("Teaching-learning-based optimisation", ["bio-inspired-computing/08-teaching-learning-based-optimisation"]),
    ("Models in computational neuroscience", ["bio-inspired-computing/04-models-in-computational-neuroscience"]),
    ("Models in cognitive neuroscience", ["bio-inspired-computing/05-models-in-cognitive-neuroscience"]),
    ("Models of biological computation in bioinformatics", ["bio-inspired-computing/06-biological-computation-in-bioinformatics"]),
  ]),
  dict(level=400, sem=1, code="SSG 439", title="Production Planning and Inventory Control", units="2", status=f"Elective ({IME})", topics=[
    ("Production and production systems", ["production-planning-and-inventory-control/01-production-and-production-systems"]),
    ("Production planning and control: objectives, need, limitations and issues", ["production-planning-and-inventory-control/02-production-planning-and-control"]),
    ("Routing, loading and scheduling; the master production schedule", ["production-planning-and-inventory-control/03-routing-loading-and-scheduling"]),
    ("Dispatching, follow-up, inspection and tooling", ["production-planning-and-inventory-control/04-dispatching-follow-up-and-inspection"]),
    ("Sequencing rules and Gantt charts", ["production-planning-and-inventory-control/05-sequencing-and-gantt-charts"]),
    ("Demand types", ["production-planning-and-inventory-control/06-demand-types"]),
    ("Forecasting", ["production-planning-and-inventory-control/07-forecasting", "production-planning-and-inventory-control/08-forecasting-by-regression-and-correlation"]),
    ("Aggregate planning", ["production-planning-and-inventory-control/09-aggregate-planning"]),
    ("Capacity planning", ["production-planning-and-inventory-control/10-capacity-planning"]),
    ("Assembly line balancing", ["production-planning-and-inventory-control/11-assembly-line-balancing"]),
    ("Inventory in manufacturing and distribution", ["production-planning-and-inventory-control/12-inventory-in-manufacturing-and-distribution"]),
    ("Objectives of inventory management", ["production-planning-and-inventory-control/13-objectives-and-planning-levels"]),
    ("Planning levels", ["production-planning-and-inventory-control/13-objectives-and-planning-levels"]),
    ("Costing types", ["production-planning-and-inventory-control/14-inventory-costs"]),
    ("Order point systems", ["operations-research/20-inventory-models", "operations-research/21-inventory-policies-by-hand"]),
    ("Order quantities", ["production-planning-and-inventory-control/14-inventory-costs"]),
    ("ABC analysis", ["production-planning-and-inventory-control/15-abc-analysis"]),
    ("Purchasing", ["production-planning-and-inventory-control/16-purchasing"]),
    ("Material requirements planning (MRP)", ["production-planning-and-inventory-control/17-material-requirements-planning"]),
    ("Just-in-time and kanban", ["production-planning-and-inventory-control/18-jit-and-kanban"]),
    ("Distribution requirements planning (DRP)", ["production-planning-and-inventory-control/19-distribution-requirements-planning"]),
    ("Warehouse control", ["production-planning-and-inventory-control/20-warehouse-control"]),
  ]),
  # ---------------- 400 Level, second semester ----------------
  dict(level=400, sem=2, code="SIW 400", title="Industrial Training", units="6", status="Compulsory", outline=False,
       note="SIW 400 is the industrial training placement (SIWES). It has no topics to study."),
  # ---------------- 500 Level, first semester ----------------
  dict(level=500, sem=1, code="ECN 451", title="Engineering Economics", units="2", status="Compulsory",
       outline=False, subject=("engineering-economics/index", "Engineering Economics")),
  dict(level=500, sem=1, code="SSG 511", title="Computer Graphics", units="2", status="Compulsory", topics=[
    ("The graphics process", ["computer-graphics/01-introduction-to-computer-graphics"]),
    ("Line drawing", ["computer-graphics/03-line-drawing-and-antialiasing-1"]),
    ("Homogeneous coordinates", ["computer-graphics/11-vectors-in-graphics-1"]),
    ("Projective geometry", ["computer-graphics/14-2d-and-3d-transformations-1"]),
    ("Rendering", ["computer-graphics/25-how-rendering-works"]),
    ("Object modelling", ["computer-graphics/26-geometry-and-meshes"]),
    ("Polyhedral representations", ["computer-graphics/26-geometry-and-meshes"]),
    ("Surface modelling", ["computer-graphics/26-geometry-and-meshes"]),
    ("Procedural modelling", ["computer-graphics/27-procedural-modelling"]),
    ("Projective transformations", ["computer-graphics/28-the-transform-pipeline"]),
    ("Reflectance models", ["computer-graphics/30-shading-and-lighting"]),
    ("Texture mapping", ["computer-graphics/31-textures-and-sampling"]),
    ("Visualisation and simulation of engineering systems", ["computer-graphics/38-comsol-ink-jet-breakup"]),
    ("COMSOL Multiphysics", ["computer-graphics/38-comsol-ink-jet-breakup"]),
    ("Adobe packages", ["computer-graphics/39-adobe-graphics-packages"]),
    ("3D solid modelling and design", ["engineering-design-and-prototyping/20-cad-and-simulation"]),
    ("Numerical simulation in engineering design", ["engineering-design-and-prototyping/20-cad-and-simulation"]),
    ("Autodesk packages", ["engineering-design-and-prototyping/21-cad-packages"]),
    ("NASTRAN", ["finite-element-method/09-nastran"]),
  ]),
  dict(level=500, sem=1, code="SSG 513", title="Techniques of Planning and Scheduling", units="2",
       status=f"Elective ({IME})", prereq="SSG 317", topics=[
    ("Project definition", ["planning-and-scheduling/01-what-a-project-is"]),
    ("Work breakdown structure", ["planning-and-scheduling/06-work-breakdown-structure"]),
    ("Scheduling and control models", ["planning-and-scheduling/08-network-diagrams-1"]),
    ("Activity on arrow (AOA)", ["planning-and-scheduling/09-network-diagrams-2"]),
    ("Activity on node (AON)", ["planning-and-scheduling/08-network-diagrams-1"]),
    ("Optimal schedules", ["planning-and-scheduling/24-crashing-1"]),
    ("Allocation of resources", ["planning-and-scheduling/27-resources-1"]),
    ("Bar charts", ["planning-and-scheduling/35-bar-charts-line-of-balance-and-time-location-charts"]),
    ("Line of balance", ["planning-and-scheduling/35-bar-charts-line-of-balance-and-time-location-charts"]),
    ("Time and location charts", ["planning-and-scheduling/35-bar-charts-line-of-balance-and-time-location-charts"]),
    ("Documentation and reporting", ["planning-and-scheduling/36-the-master-schedule"]),
    ("Computer applications", ["planning-and-scheduling/36-the-master-schedule"]),
    ("Time and cost control", ["planning-and-scheduling/39-earned-value"]),
    ("Progress monitoring and evaluation", ["planning-and-scheduling/39-earned-value"]),
  ]),
  dict(level=500, sem=1, code="SSG 515", title="Mechanics and Robotic Systems II", units="3",
       status=f"Elective ({AIM})", prereq="SSG 437", topics=[
    ("Numerical methods for inverse kinematics of manipulators", ["mechatronics/31-numerical-inverse-kinematics"]),
    ("Handling redundancy", ["mechatronics/32-redundancy-and-singularities"]),
    ("Handling singularities", ["mechatronics/32-redundancy-and-singularities"]),
    ("Manipulator performance evaluation", ["mechatronics/33-manipulator-performance-evaluation"]),
    ("Manipulator optimisation", ["mechatronics/33-manipulator-performance-evaluation"]),
    ("Kinematics of parallel manipulators", ["mechatronics/34-parallel-manipulators"]),
    ("Dynamics of parallel manipulators", ["mechatronics/35-robot-dynamics"]),
    ("Multi-fingered hand grasping", ["mechatronics/36-multi-fingered-grasping"]),
    ("Multi-fingered manipulation", ["mechatronics/36-multi-fingered-grasping"]),
    ("Obstacle avoidance", ["mechatronics/37-compliant-motion-and-obstacle-avoidance"]),
    ("Robot constrained motion", ["mechatronics/37-compliant-motion-and-obstacle-avoidance"]),
    ("Robot compliant motion", ["mechatronics/37-compliant-motion-and-obstacle-avoidance"]),
  ]),
  dict(level=500, sem=1, code="SSG 517", title="Systems Simulation II", units="3", status="Compulsory",
       prereq="SSG 437", topics=[
    ("Discrete event simulation", ["systems-simulation/11-discrete-event-simulation"]),
    ("Simulating service systems", ["systems-simulation/12-queueing-systems-1"]),
    ("Principles of simulation languages", ["systems-simulation/25-gpss-1"]),
    ("GPSS/H", ["systems-simulation/25-gpss-1", "systems-simulation/26-gpss-2", "systems-simulation/50-gpss-3"]),
    ("Simulating production systems", ["systems-simulation/27-model-building-1"]),
    ("Analysis of simulation input data", ["systems-simulation/29-input-analysis-1"]),
    ("Model validation", ["systems-simulation/33-verification-and-validation-1"]),
    ("Analysis of simulation output data", ["systems-simulation/36-output-analysis"]),
    ("Arena", ["systems-simulation/37-arena-1"]),
    ("SLX", ["systems-simulation/41-slx"]),
    ("ProModel", ["systems-simulation/42-promodel"]),
    ("Extend", ["systems-simulation/43-extend"]),
  ]),
  dict(level=500, sem=1, code="SSG 518", title="Artificial Intelligence II", units="2",
       status=f"Elective ({AIM}, with SSG 535 as the alternative)", prereq="SSG 311", topics=[
    ("Problem solving", ["artificial-intelligence/01-foundations/08-problem-solving-in-ai"]),
    ("Search methods in AI problems", ["artificial-intelligence/02-uninformed-search/01-what-search-is"]),
    ("Heuristic approaches to state space search", ["artificial-intelligence/03-heuristic-search/01-heuristics-and-heuristic-search"]),
    ("The minimax algorithm", ["artificial-intelligence/04-adversarial-search/02-minimax-1"]),
    ("Alpha-beta pruning", ["artificial-intelligence/04-adversarial-search/05-alpha-beta-pruning-1"]),
    ("Pattern recognition", ["machine-learning/06-classical-ml/32-pattern-recognition-1"]),
    ("Parametric and non-parametric training of pattern classifiers", ["machine-learning/06-classical-ml/35-parametric-and-non-parametric-classifiers-1"]),
    ("Self-organising systems", ["machine-learning/11-other-architectures/04-self-organising-systems-1"]),
    ("Rational decision making", ["machine-learning/11-other-architectures/07-rational-decision-making-1"]),
    ("Information theory", ["information-theory/01-what-information-is"]),
  ]),
  dict(level=500, sem=1, code="SSG 530", title="Final Year Project I", units="3", status="Compulsory",
       note="Students, in groups of two to five, carry out a project that "
            "shows principles from courses taken across the degree. The "
            "[[research/index|Research]] subject covers running a study and writing it up."),
  dict(level=500, sem=1, code="SSG 531", title="Control Theory II", units="2", status=f"Elective ({AEMC})", topics=[
    ("The phase plane portrait", ["control-theory/87-phase-plane-1"]),
    ("Linearisation of non-linear second-order systems (Lyapunov's first method)", ["control-theory/91-phase-plane-5"]),
    ("Limit cycles", ["control-theory/93-limit-cycles-1"]),
    ("Relaxation oscillations", ["control-theory/97-lienards-equation-1"]),
    ("Liénard's equation", ["control-theory/97-lienards-equation-1"]),
    ("Gradient system decomposition", ["control-theory/107-gradient-system-decomposition"]),
    ("The circle criterion", ["control-theory/108-absolute-stability-1"]),
    ("The Popov criterion", ["control-theory/109-absolute-stability-2"]),
    ("Envelope methods", ["control-theory/110-envelope-methods"]),
  ]),
  dict(level=500, sem=1, code="SSG 532", title="Engineering Design and Prototyping", units="2", status="Compulsory", topics=[
    ("A holistic view of engineering design", ["engineering-design-and-prototyping/01-introduction-to-engineering-design-and-prototyping"]),
    ("Designing a system component", ["engineering-design-and-prototyping/02-the-design-process"]),
    ("Design requirements and constraints", ["engineering-design-and-prototyping/06-requirements-and-requirement-writing"]),
    ("Conceiving a design", ["engineering-design-and-prototyping/08-concept-generation-1"]),
    ("Hand sketching", ["engineering-design-and-prototyping/09-concept-generation-2"]),
    ("Design iteration", ["engineering-design-and-prototyping/14-concept-refinement"]),
    ("CAD modelling", ["engineering-design-and-prototyping/20-cad-and-simulation"]),
    ("CAE analysis", ["engineering-design-and-prototyping/20-cad-and-simulation"]),
    ("Multi-objective design optimisation", ["engineering-design-and-prototyping/22-multi-objective-design-optimisation"]),
    ("Testing", ["engineering-design-and-prototyping/27-prototyping-and-testing-protocols"]),
    ("Rapid prototyping", ["engineering-design-and-prototyping/28-rapid-prototyping"]),
    ("CNC machining", ["engineering-design-and-prototyping/28-rapid-prototyping"]),
    ("CAM programming", ["engineering-design-and-prototyping/29-cam-programming"]),
    ("Verifying requirements by structural testing", ["engineering-design-and-prototyping/33-verification-validation-and-testing"]),
    ("Manufacturing", ["engineering-design-and-prototyping/34-manufacturing-processes"]),
    ("Human creativity in design", ["engineering-design-and-prototyping/40-design-thinking"]),
  ],
       note="Students work in teams of two to three. In phase one each team designs, builds and tests a "
            "structural component to a set of requirements. In phase two it optimises that design with "
            "structural analysis software, using the phase-one prototype as the baseline."),
  dict(level=500, sem=1, code="SSG 533", title="Computational Methods I", units="3", status=f"Elective ({AEMC})",
       units_note="The level table gives 3 units; the course outline gives 2.", topics=[
    ("The finite element method", ["continuum-mechanics/19-computational-methods-and-fem"]),
    ("Truss elements", ["finite-element-method/02-truss-elements"]),
    ("Beam elements", ["finite-element-method/03-beam-elements"]),
    ("Rigid elements in an elastic environment", ["finite-element-method/04-rigid-elements-in-an-elastic-environment"]),
    ("Static analysis of complex structures", ["finite-element-method/05-static-analysis-of-complex-structures"]),
    ("Systems of ordinary differential equations in a finite element formulation", ["finite-element-method/06-odes-in-a-finite-element-formulation"]),
    ("Dynamic analysis of complex structures", ["finite-element-method/07-dynamic-analysis-of-complex-structures"]),
  ]),
  dict(level=500, sem=1, code="SSG 535", title="Introduction to Machine Learning", units="2",
       status=f"Elective ({AIM}, with SSG 518 as the alternative)", topics=[
    ("Evaluation", ["machine-learning/05-model-evaluation/01-evaluation-metrics-1"]),
    ("Instance-based learning", ["machine-learning/06-classical-ml/01-instance-based-learning"]),
    ("Decision trees", ["machine-learning/06-classical-ml/09-decision-trees-1"]),
    ("Bayesian networks", ["machine-learning/06-classical-ml/21-bayesian-networks-1"]),
    ("Kernel machines", ["machine-learning/06-classical-ml/25-kernel-machines-1"]),
    ("Clustering", ["machine-learning/06-classical-ml/27-clustering-1"]),
    ("Inductive logic programming", ["machine-learning/06-classical-ml/31-inductive-logic-programming"]),
    ("Examples from vision", ["machine-learning/09-computer-vision/01-cnns"]),
    ("Examples from language understanding", ["machine-learning/10-sequence-models-and-nlp/01-nlp-and-embeddings"]),
  ]),
  dict(level=500, sem=1, code="SSG 537", title="Human Factors Engineering and Ergonomics", units="3",
       status=f"Elective ({IME})",
       units_note="The level table gives 3 units; the course outline gives 2.", topics=[
    ("What ergonomics is", ["human-factors-and-ergonomics/01-what-ergonomics-is"]),
    ("The history of ergonomics", ["human-factors-and-ergonomics/01-what-ergonomics-is"]),
    ("The benefits of ergonomics", ["human-factors-and-ergonomics/01-what-ergonomics-is"]),
    ("The scientific foundation of ergonomics", ["human-factors-and-ergonomics/02-the-science-behind-ergonomics"]),
    ("The principles of ergonomics", ["human-factors-and-ergonomics/02-the-science-behind-ergonomics"]),
    ("Designing human-work systems", ["human-factors-and-ergonomics/03-designing-human-work-and-human-technology-systems"]),
    ("Designing human-technology systems", ["human-factors-and-ergonomics/03-designing-human-work-and-human-technology-systems"]),
    ("Work method analysis", ["human-factors-and-ergonomics/04-work-method-analysis"]),
    ("Time and motion studies", ["human-factors-and-ergonomics/05-time-and-motion-studies"]),
    ("Developing time standards", ["human-factors-and-ergonomics/06-time-standards"]),
    ("Manual work design", ["human-factors-and-ergonomics/07-designing-manual-work"]),
    ("Workstation design", ["human-factors-and-ergonomics/08-workstation-design"]),
    ("Equipment design", ["human-factors-and-ergonomics/09-equipment-tool-and-control-design"]),
    ("Tool design", ["human-factors-and-ergonomics/09-equipment-tool-and-control-design"]),
    ("Control design", ["human-factors-and-ergonomics/09-equipment-tool-and-control-design"]),
    ("Noise", ["human-factors-and-ergonomics/10-work-environment-1"]),
    ("Vibration", ["human-factors-and-ergonomics/10-work-environment-1"]),
    ("Illumination", ["human-factors-and-ergonomics/11-work-environment-2"]),
    ("Climate", ["human-factors-and-ergonomics/12-work-environment-3"]),
    ("Ventilation", ["human-factors-and-ergonomics/12-work-environment-3"]),
    ("Radiation", ["human-factors-and-ergonomics/13-work-environment-4"]),
    ("Chemical substances", ["human-factors-and-ergonomics/13-work-environment-4"]),
    ("Occupational health and safety", ["human-factors-and-ergonomics/14-occupational-health-and-safety"]),
    ("Information coding", ["human-factors-and-ergonomics/15-cognitive-work-design-1"]),
    ("Display design", ["human-factors-and-ergonomics/15-cognitive-work-design-1"]),
    ("Human-computer interaction", ["human-factors-and-ergonomics/16-cognitive-work-design-2"]),
    ("User experience", ["human-factors-and-ergonomics/16-cognitive-work-design-2"]),
    ("Shiftwork", ["human-factors-and-ergonomics/17-shiftwork-and-working-hours"]),
    ("Working hours", ["human-factors-and-ergonomics/17-shiftwork-and-working-hours"]),
    ("Problem-solving tools", ["human-factors-and-ergonomics/18-ergonomics-problem-solving-tools"]),
    ("Consumer product design for a global market", ["human-factors-and-ergonomics/19-designing-products-for-a-global-market"]),
    ("Human factors and user desires across cultures", ["human-factors-and-ergonomics/19-designing-products-for-a-global-market"]),
    ("Visual inspection", ["human-factors-and-ergonomics/20-visual-inspection-and-industrial-applications"]),
    ("Other industrial applications", ["human-factors-and-ergonomics/20-visual-inspection-and-industrial-applications"]),
  ]),
  # ---------------- 500 Level, second semester ----------------
  dict(level=500, sem=2, code="CIL 524", title="Introduction to Engineering Contract", units="1", status="Compulsory",
       outline=False),
  dict(level=500, sem=2, code="BUS 430", title="Management for Engineers", units="1", status="Compulsory",
       outline=False),
  dict(level=500, sem=2, code="SSG 521", title="Engineering Project Handling", units="1", status="Elective", topics=[
    ("Introduction to project management", ["planning-and-scheduling/01-what-a-project-is"]),
    ("Project definition", ["planning-and-scheduling/01-what-a-project-is"]),
    ("Organisation strategy", ["planning-and-scheduling/02-the-project-environment"]),
    ("Project management organisation", ["planning-and-scheduling/02-the-project-environment"]),
    ("Developing a project plan", ["planning-and-scheduling/04-pmbok-1"]),
    ("Risk management", ["systems-engineering/11-risk-and-failure-analysis"]),
    ("Project time estimation", ["planning-and-scheduling/19-pert-1"]),
    ("Project cost estimation", ["engineering-economics/19-cost-estimation-1"]),
    ("Reducing project lead time", ["planning-and-scheduling/24-crashing-1"]),
    ("Resource scheduling", ["planning-and-scheduling/27-resources-1"]),
    ("Project selection", ["planning-and-scheduling/34-project-scoring-models"]),
    ("MS Project", ["planning-and-scheduling/37-ms-project"]),
    ("The PMT tool", ["planning-and-scheduling/38-the-pmt-tool"]),
    ("Monitoring progress", ["planning-and-scheduling/39-earned-value"]),
    ("Leadership and project management", ["planning-and-scheduling/40-leadership-and-project-management"]),
    ("Managing project teams", ["planning-and-scheduling/41-managing-project-teams"]),
    ("Partnering", ["planning-and-scheduling/42-partnering"]),
    ("Project closure", ["planning-and-scheduling/43-project-closure"]),
  ]),
  dict(level=500, sem=2, code="SSG 522", title="Systems Analysis and Dynamics", units="2", status="Compulsory", topics=[
    ("The fundamental postulates of systems analysis", ["systems-engineering/02-the-postulates-of-systems-analysis"]),
    ("Signals", ["digital-signal-processing/01-signals-and-systems"]),
    ("Information", ["information-theory/01-what-information-is"]),
    ("Feedback", ["control-theory/01-what-control-theory-is-1"]),
    ("Dynamic system variables", ["control-theory/03-modelling-1"]),
    ("Relationships between a model's variables", ["mechatronics/13-mechanical-system-elements"]),
    ("Writing the equations of a dynamic model network", ["mechatronics/14-translational-systems"]),
    ("Representing a system model", ["control-theory/13-block-diagrams-1"]),
    ("Solving system equations analytically", ["control-theory/19-time-response-1"]),
    ("Free response of linear systems", ["control-theory/19-time-response-1"]),
    ("Forced response of linear systems", ["control-theory/19-time-response-1"]),
    ("Parameter variation and system changes", ["control-theory/30-sensitivity-to-parameter-changes-1"]),
  ]),
  dict(level=500, sem=2, code="SSG 523", title="Computational Methods II", units="3", status=f"Elective ({AEMC})",
       units_note="The level table gives 3 units; the course outline gives 2.", topics=[
    ("Solid modelling", ["engineering-design-and-prototyping/20-cad-and-simulation"]),
    ("Finite element analysis of 1D, 2D and 3D structures", ["continuum-mechanics/19-computational-methods-and-fem"]),
    ("Finite element analysis of heat transfer", ["finite-element-method/08-fea-of-heat-transfer"]),
    ("Finite element analysis of fluids", ["continuum-mechanics/17-viscous-fluids-and-navier-stokes"]),
    ("Using finite element software", ["computer-graphics/38-comsol-ink-jet-breakup"]),
  ]),
  dict(level=500, sem=2, code="SSG 524", title="Automated Reasoning", units="2", status=f"Elective ({AIM})", topics=[
    ("Expert systems", ["artificial-intelligence/06-logic-and-knowledge/08-implementing-expert-systems"]),
    ("Representing knowledge", ["artificial-intelligence/06-logic-and-knowledge/01-representing-knowledge"]),
    ("The case for logic", ["artificial-intelligence/06-logic-and-knowledge/02-the-case-for-logic"]),
    ("Reasoning with knowledge", ["artificial-intelligence/06-logic-and-knowledge/03-reasoning-with-knowledge"]),
    ("Logic programming", ["artificial-intelligence/06-logic-and-knowledge/04-logic-programming"]),
    ("Prolog", ["artificial-intelligence/06-logic-and-knowledge/05-prolog"]),
    ("AI applications of logic programming", ["artificial-intelligence/06-logic-and-knowledge/06-ai-applications-of-logic-programming"]),
    ("Lisp", ["artificial-intelligence/06-logic-and-knowledge/07-lisp"]),
    ("Implementing an expert system", ["artificial-intelligence/06-logic-and-knowledge/08-implementing-expert-systems"]),
    ("Planning", ["artificial-intelligence/07-planning/01-planning"]),
    ("Machine learning", ["machine-learning/01-foundations-of-ml/01-what-is-ai"]),
    ("Natural language processing", ["machine-learning/10-sequence-models-and-nlp/01-nlp-and-embeddings"]),
  ]),
  dict(level=500, sem=2, code="SSG 525", title="Facility Planning", units="2", status=f"Elective ({IME})", topics=[
    ("Facility location", ["operations-research/07-integer-programming"]),
    ("Facility layout", ["facility-planning/02-facility-layout"]),
    ("Material handling systems design", ["facility-planning/03-material-handling-systems-design"]),
    ("Analytical solution procedures for layout", ["facility-planning/04-analytical-layout-procedures"]),
    ("Computerised layout approaches", ["facility-planning/05-computerised-layout-approaches"]),
  ]),
  dict(level=500, sem=2, code="SSG 526", title="Mechanics of the Continua", units="2", status=f"Elective ({AEMC})", topics=[
    ("Tensors in different coordinate systems", ["continuum-mechanics/02-index-notation-and-tensors-1", "continuum-mechanics/02-index-notation-and-tensors-2", "continuum-mechanics/02-index-notation-and-tensors-3"]),
    ("Eulerian and Lagrangian descriptions", ["continuum-mechanics/08-kinematics-of-deformation"]),
    ("Analysis of deformation", ["continuum-mechanics/08-kinematics-of-deformation"]),
    ("Analysis of stress", ["continuum-mechanics/11-stress"]),
    ("The basic physical laws of a moving continuum", ["continuum-mechanics/12-conservation-laws"]),
  ]),
  dict(level=500, sem=2, code="SSG 527", title="Control of Robots and Human Arms", units="2",
       status=f"Elective ({AIM}, with SSG 528 as the alternative)", topics=[
    ("Robot arm design", ["mechatronics/29-serial-and-parallel-manipulators"]),
    ("Robot actuation", ["robotics/03-actuators-and-motion"]),
    ("Identifying actuator dynamics", ["robotics/09-dynamics"]),
    ("Identifying joint dynamics", ["robotics/09-dynamics"]),
    ("Inertial parameter estimation", ["robotics/09-dynamics"]),
    ("Model-based position control", ["robotics/09-dynamics"]),
    ("Model-based force control", ["robotics/09-dynamics"]),
    ("Kinematic calibration", ["robotics/10-kinematic-calibration"]),
    ("Teleoperation", ["robotics/11-robot-control"]),
    ("Human operator dynamics", ["robotics/12-human-operator-dynamics"]),
  ]),
  dict(level=500, sem=2, code="SSG 528", title="Manufacturing Systems Automation", units="2",
       status=f"Elective ({AEMC}; {IME}; {AIM}, with SSG 527 as the alternative)", topics=[
    ("Numerical control (NC)", ["manufacturing-systems-automation/02-numerical-control"]),
    ("Computer numerical control (CNC)", ["engineering-design-and-prototyping/28-rapid-prototyping"]),
    ("Direct numerical control (DNC)", ["manufacturing-systems-automation/03-direct-numerical-control"]),
    ("Materials handling", ["manufacturing-systems-automation/04-materials-handling"]),
    ("Robotics in manufacturing", ["robotics/01-what-robotics-actually-is"]),
    ("Group technology", ["manufacturing-systems-automation/05-group-technology"]),
    ("Flexible manufacturing systems", ["manufacturing-systems-automation/06-flexible-manufacturing-systems"]),
    ("Process planning and control", ["manufacturing-systems-automation/07-process-planning-and-control"]),
    ("Computer integrated manufacturing (CIM)", ["manufacturing-systems-automation/08-computer-integrated-manufacturing"]),
  ]),
  dict(level=500, sem=2, code="SSG 529", title="Systems Animation", units="3", status=f"Elective ({IME})", topics=[
    ("Procedural modelling", ["computer-graphics/27-procedural-modelling"]),
    ("Animation", ["computer-graphics/34-animation-and-simulation"]),
    ("Animating systems models", ["systems-simulation/44-animating-simulation-models"]),
    ("Using animation software", ["systems-simulation/45-animation-software"]),
    ("Proof Animation", ["systems-simulation/46-proof-animation"]),
  ]),
  dict(level=500, sem=2, code="SSG 542", title="Image Processing", units="3", status=f"Elective ({AIM})",
       units_note="The course outline lists this course as SSG 512.", topics=[
    ("The psychophysics of vision", ["image-processing/02-the-psychophysics-of-vision"]),
    ("Properties of images", ["image-processing/03-properties-of-images"]),
    ("Digitising images", ["image-processing/04-digitising-images"]),
    ("Sampling images", ["digital-signal-processing/02-sampling-and-aliasing"]),
    ("Displaying images", ["computer-graphics/02-graphics-systems-and-display-hardware"]),
    ("Geometric processing", ["image-processing/05-geometric-processing"]),
    ("Algebraic processing", ["image-processing/06-algebraic-processing"]),
    ("Spatial filtering", ["image-processing/07-spatial-filtering"]),
    ("Binary image analysis", ["image-processing/08-binary-image-analysis"]),
    ("Segmentation", ["image-processing/09-segmentation"]),
    ("Describing lines and shapes", ["image-processing/10-describing-lines-and-shapes"]),
    ("Representation", ["image-processing/11-representation"]),
    ("Image coding", ["information-theory/03-source-coding-and-compression"]),
    ("Image transmission", ["information-theory/05-channel-capacity-and-noise"]),
    ("Scene analysis", ["image-processing/12-scene-analysis"]),
    ("Software and hardware systems", ["image-processing/13-image-processing-software-and-hardware"]),
    ("Applications", ["machine-learning/09-computer-vision/01-cnns"]),
  ]),
  dict(level=500, sem=2, code="SSG 549", title="Systems Reliability and Maintainability", units="2", status="Compulsory", topics=[
    ("Deterministic reliability", ["reliability-engineering/02-deterministic-reliability"]),
    ("Failure mechanisms", ["continuum-mechanics/18-failure-and-yield"]),
    ("The Arrhenius model", ["reliability-engineering/03-the-arrhenius-model"]),
    ("Screening", ["reliability-engineering/04-screening"]),
    ("Statistical reliability", ["engineering-design-and-prototyping/31-reliability"]),
    ("Reliability quantities and derived quantities", ["engineering-design-and-prototyping/31-reliability"]),
    ("The negative exponential distribution", ["mathematics/05-probability-statistics/04-random-variables-and-distributions/01-distributions"]),
    ("The normal distribution", ["mathematics/05-probability-statistics/04-random-variables-and-distributions/01-distributions"]),
    ("The lognormal distribution", ["reliability-engineering/05-life-distribution-measurements"]),
    ("The Weibull distribution", ["reliability-engineering/05-life-distribution-measurements"]),
    ("The gamma distribution", ["mathematics/05-probability-statistics/04-random-variables-and-distributions/08-the-gamma-distribution"]),
    ("Life distribution measurements", ["reliability-engineering/05-life-distribution-measurements"]),
    ("Reliability models", ["engineering-design-and-prototyping/31-reliability"]),
    ("Non-maintained systems", ["reliability-engineering/06-non-maintained-systems"]),
    ("Maintained systems", ["reliability-engineering/07-maintained-systems"]),
    ("Operational reliability", ["engineering-design-and-prototyping/31-reliability"]),
    ("Evaluation methods", ["reliability-engineering/09-reliability-evaluation-methods"]),
  ]),
  dict(level=500, sem=2, code="SSG 560", title="Final Year Project II", units="3", status="Compulsory",
       note="This is the second half of the project started in "
            "[[old-unilag-systems-engineering/500l/ssg-530-final-year-project-i|SSG 530]]."),
]

from old_unilag_subtopics import SUBTOPICS, PAPERS  # noqa: E402  (sub-topic data and the standard)

def lesson_title(p):
    m = re.search(r"^# (.+)$", (ROOT / (p + ".md")).read_text(), re.M)
    return m.group(1).strip() if m else p.rsplit("/", 1)[-1]

def slug(c):
    return (c["code"].lower().replace(" ", "-") + "-" +
            re.sub(r"[^a-z0-9]+", "-", c["title"].lower()).strip("-"))

def exists(p):
    return (ROOT / (p + ".md")).exists() or (ROOT / p / "index.md").exists()

missing = []
def link(p, text):
    if not exists(p):
        missing.append(p)
    return f"[[{p}|{text}]]"

def anchor(target, text):
    """A link to one heading of a lesson; fails the run if the file or heading is missing."""
    p, h = target.split("#", 1)
    f = ROOT / (p + ".md")
    # the heading must exist exactly once, or the link would land on the wrong one
    if not f.exists() or len(re.findall(r"^#{2,4} " + re.escape(h) + r"\s*$", f.read_text(), re.M)) != 1:
        missing.append(target)
    return f"[[{target}|{text}]]"

SEM = {1: "first semester", 2: "second semester"}
def page(c):
    return f"{c['level']}l/{slug(c)}"

# ---- the contents layout (his call, 2026-12-10: SSG 511's layout on every page) ----
# Under each topic: every part (lesson `##` heading) you read, in the order the lessons
# teach it, each linked straight to it; runs of worked examples grouped into one line.
# Courses with SUBTOPICS data: the parts start at the topic's first sub-topic heading; a lesson
#   in the same folder as the topic's own lesson runs on to where another topic's sub-topic
#   starts (or the end of the teaching), a lesson borrowed from another folder gives only the
#   named sub-topics and the worked examples after them. Sub-topic names are the labels, and
#   "(asked in past papers)" comes from them.
# Courses without it: every part of the topic's lesson; a lesson shared by several topics is
#   split where each topic's name best matches a heading.
# MANUAL courses keep the hand-made list already on their page (read back from the file).
MANUAL = {"SSG 511"}
INTRO = ("Read the topics in order. Under each topic is every part you read, in the order the lessons teach it, "
         "and each one links straight to it. Where a line says *worked examples*, start at the first one and work through them all.")
END_SUB = re.compile(r"^(Check your understanding|Check yourself|Words used in this note|Practice|Before moving on|Related|About this lesson|Flashcards|Quiz|Next|Exercises|Questions)", re.I)
SKIP_SUB = re.compile(r"^(Seeing |Common (pitfalls|mistakes)|Think of it like this|Before you start|In words|The kid version|Picture it)", re.I)
END_ALL = re.compile(r"^(Check your understanding|Check yourself|Words used in this note|Practice|Before moving on|Related|About this lesson|Flashcards|Quiz|Next|Exercises|Questions|Key ideas|Summary|Common (pitfalls|mistakes))", re.I)
SKIP_ALL = re.compile(r"^(Seeing |Think of it like this|Before you start|In words|The kid version|Picture it|Terms|More terms)", re.I)
TERMS = re.compile(r"^(Terms|More terms)", re.I)
EXAMPLE = re.compile(r"\bexamples?\b|^worked\b", re.I)
STOP = set("the and of a an in to for with its their on by from as at or is are into using about how what why two three one".split())

def lfile(p):
    f = ROOT / (p + ".md")
    return f if f.exists() else ROOT / p / "index.md"

def is_stub(p):
    return "status: stub" in lfile(p).read_text().split("\n---", 1)[0]

def all_headings(p):
    return [h.strip() for h in re.findall(r"^## (.+)$", lfile(p).read_text(), re.M)]

def grouped(items, labels):
    """items: [(heading, target)] -> list lines; runs of worked examples become one line."""
    out, k = [], 0
    while k < len(items):
        h, tgt = items[k]; run = [items[k]]
        while (EXAMPLE.search(h) and k + len(run) < len(items)
               and EXAMPLE.search(items[k + len(run)][0]) and items[k + len(run)][1] not in labels):
            run.append(items[k + len(run)])
        if len(run) >= 2:
            pre = h.split(":")[0].strip() if ":" in h else ""
            lab = (pre + " worked examples") if pre and not EXAMPLE.search(pre) else "Worked examples"
            out.append(f"   - {anchor(tgt, lab)} ({len(run)})")
        else:
            name, asked = labels.get(tgt, (h, False))
            out.append(f"   - {anchor(tgt, name)}" + (" *(asked in past papers)*" if asked else ""))
        k += len(run)
    return out

def parts_from_subtopics(t, paths, d, owner):
    labels = {}
    for name, target, _, asked in d["subs"]:
        labels.setdefault(target, (name, asked))
    lessons = []
    for _, target, _, _ in d["subs"]:
        lp = target.split("#")[0]
        if lp not in lessons: lessons.append(lp)
    out = []
    for lp in lessons:
        hs = all_headings(lp)
        mine = [hs.index(target.split("#", 1)[1]) for _, target, _, _ in d["subs"]
                if target.split("#")[0] == lp and target.split("#", 1)[1] in hs]
        if not mine:
            missing.append(f"{lp} (no sub-topic heading of '{t}' found)"); continue
        start, last = min(mine), max(mine)
        borrowed = lp.rsplit("/", 1)[0] != paths[0].rsplit("/", 1)[0]
        items = []
        for j in range(start, len(hs)):
            h = hs[j]; tgt = f"{lp}#{h}"
            if END_SUB.match(h): break
            if j > last and owner.get(tgt, t) != t: break           # the next topic starts here
            if borrowed and j > last and not (EXAMPLE.search(h) or SKIP_SUB.match(h)): break
            if j > start and owner.get(tgt, t) != t and tgt not in labels: continue
            if SKIP_SUB.match(h) and tgt not in labels: continue
            if TERMS.match(h) and tgt not in labels: continue
            items.append((h, tgt))
        out += grouped(items, labels)
    return out

def words(s):
    return {w[:6] for w in re.findall(r"[a-z0-9]+", s.lower().replace("'", "")) if w not in STOP and len(w) > 2}

def teaching(p):
    hs = []
    for h in all_headings(p):
        if END_ALL.match(h): break
        if not SKIP_ALL.match(h): hs.append(h)
    return hs

def plain(p, hs):
    return grouped([(h, f"{p}#{h}") for h in hs], {})

def contents(c):
    topics = c["topics"]
    subs = SUBTOPICS.get(c["code"], {})
    owner = {}
    for t, d in subs.items():
        for _, target, _, _ in d["subs"]:
            owner.setdefault(target, t)
    body, note = {}, {}
    users = {}                                   # lessons of topics with no sub-topic data
    for i, (t, ps) in enumerate(topics):
        if ps is None:
            continue
        if all(is_stub(p) for p in ps):
            body[i] = []                         # the app marks a stub link "(coming soon)" itself
        elif t in subs:
            body[i] = parts_from_subtopics(t, ps, subs[t], owner)
        elif len(ps) > 1:
            body[i] = [l for p in ps for l in plain(p, teaching(p))]
        else:
            users.setdefault(ps[0], []).append(i)
    for p, idx in users.items():
        hs = teaching(p)
        if len(idx) == 1:
            body[idx[0]] = plain(p, hs); continue
        best = {}
        for i in idx:
            tw = words(topics[i][0])
            s, negj = max((len(tw & words(h)), -j) for j, h in enumerate(hs)) if hs else (0, 0)
            if s > 0: best[i] = -negj
        if not best:
            body[idx[0]] = plain(p, hs)
            for i in idx[1:]:
                body[i] = [f"   - Taught together with {topics[idx[0]][0]} above: {link(p, 'read the same lesson')}"]
            continue
        starts = sorted(set(best.values())); starts[0] = 0
        for i in idx:
            if i not in best:
                o = min(best, key=lambda x: best[x])
                body[i] = [f"   - Taught together with {topics[o][0]}: {link(p, 'read the same lesson')}"]; continue
            st = best[i] if best[i] != min(best.values()) else 0
            later = [x for x in starts if x > st]
            same = [x for x in best if best[x] == best[i] and x != i]
            if same and min(same) < i:
                body[i] = [f"   - Taught together with {topics[min(same)][0]} above: the same parts"]; continue
            body[i] = plain(p, hs[st:later[0] if later else len(hs)])
    L = []
    for i, (t, ps) in enumerate(topics, 1):
        if ps is None:
            L.append(f"{i}. {t} (not written yet)"); continue
        L.append(f"{i}. **{link(ps[0], t)}**" + note.get(i - 1, ""))
        L += body.get(i - 1, [])
    return L

# ---- courses with no outline in the programme document (his call, 2026-12-17: "do the other empty
# course lists") ----
# A course whose twin in the newer CCMAS curriculum has an outline borrows that outline's topics
# (the page never names the twin: his call, 2026-12-17); the rest get the usual topics for a course of that name. Lab courses
# take their lecture course's topics. SIW 400 (industrial training) stays a note.
BORROW = {
    "FSC 112": ["CHM 101"], "FSC 115": ["PHY 101"], "PHS 121": ["PHY 102"], "PHS 122": ["LAG-PHY 104"],
    "PHS 123": ["PHY 107", "PHY 108"], "GST 102": ["GST 212"], "GST 103": ["GST 112"], "GST 105": ["GST 111"],
    "GST 307": ["ENT 211", "ENT 312"], "MEG 211": ["GET 102"], "MEG 212": ["GET 206"], "MEG 222": ["GET 205"],
    "CEG 211": ["GET 208"], "EEG 211": ["GET 201"], "EEG 219": ["GET 201"], "EEG 213": ["LAG-EEG 213"],
    "EEG 317": ["EEG 302"], "BUS 430": ["GET 501"], "CIL 524": ["GET 502"], "ECN 451": ["LAG-GET 351"],
}
WS = "engineering-drawing-and-workshop-practice/"
CT = "circuit-theory/"
CM = "continuum-mechanics/"
EEG_222 = [
    ("Inductors and capacitors", [CT + "08-inductors-and-capacitors"]),
    ("Impedance and admittance", [CT + "13-impedance-and-admittance"]),
    ("Single-phase AC power and power factor", [CT + "14-single-phase-ac-power"]),
    ("Resonance", [CT + "15-resonance"]),
    ("Three-phase power", ["power-systems-and-power-electronics/02-three-phase-power"]),
    ("How electricity reaches you: generation, transmission and distribution", ["power-systems-and-power-electronics/01-how-electricity-reaches-you"]),
]
EEG_335 = [
    ("Semiconductors and doping", ["how-computers-work/02-semiconductors/04-doping"]),
    ("The pn junction and the diode", ["how-computers-work/02-semiconductors/05-pn-junctions"]),
    ("Rectifiers", ["power-systems-and-power-electronics/10-rectifiers"]),
    ("Transistors", ["how-computers-work/03-transistors/01-what-a-transistor-is"]),
    ("The MOSFET", ["how-computers-work/03-transistors/02-mosfet-physics"]),
    ("Power semiconductor devices", ["power-systems-and-power-electronics/08-power-semiconductor-devices"]),
    ("Amplifiers and analogue signal processing", ["mechatronics/21-analogue-signal-processing"]),
]
OWN_TOPICS = {
    "MEG 111": [
        ("Workshop safety", [WS + "07-workshop-safety"]),
        ("Measuring tools", [WS + "08-measuring-tools", WS + "15-measuring-tools-2"]),
        ("Fitting shop hand tools", [WS + "09-fitting-shop-hand-tools"]),
        ("Wood shop tools", [WS + "10-wood-shop-tools"]),
    ],
    "MEG 121": [
        ("Oxy-acetylene welding", [WS + "11-oxy-acetylene-welding", WS + "12-oxy-acetylene-welding-2"]),
        ("Machine shop machines and power tools", [WS + "13-machine-shop-machines-and-power-tools", WS + "14-machine-shop-2"]),
        ("Sheet metal work", [WS + "06-sheet-metal-and-surface-modelling"]),
    ],
    "CEG 221": [
        ("Stress at a point and combined stresses", [CM + "11-stress"]),
        ("Deflection of beams", [CM + "15-beams-and-structures"]),
        ("Thermal stress and strain", [CM + "23-thermal-stress-and-strain"]),
        ("Failure and yield criteria", [CM + "18-failure-and-yield"]),
        ("Plasticity", [CM + "24-plasticity-and-rheology"]),
    ],
    "EEG 222": EEG_222, "EEG 220": EEG_222,
    "EEG 335": EEG_335, "EEG 315": EEG_335,
    "MEG 311": [
        ("Metals and alloys", ["engineering-materials-and-the-environment/02-metals-and-alloys"]),
        ("Mechanical properties of materials", ["engineering-materials-and-the-environment/05-mechanical-properties"]),
        ("Phase diagrams and the iron-carbon diagram", ["engineering-materials-and-the-environment/19-phase-diagrams-and-the-iron-carbon-diagram"]),
        ("Welding", [WS + "11-oxy-acetylene-welding", WS + "12-oxy-acetylene-welding-2"]),
        ("Machine tools: lathes, drills and milling machines", [WS + "13-machine-shop-machines-and-power-tools", WS + "14-machine-shop-2"]),
        ("Numerical control of machine tools", ["manufacturing-systems-automation/02-numerical-control"]),
        ("Non-destructive testing", ["engineering-materials-and-the-environment/21-non-destructive-testing"]),
    ],
    "GST 201": [
        ("Africa before colonial rule", ["nigerian-studies/01-nigeria-before-1800"]),
        ("Colonial rule", ["nigerian-studies/02-nigeria-under-colonial-rule"]),
        ("Becoming one country: nationalism and independence", ["nigerian-studies/03-nigeria-becomes-one-country"]),
        ("Nation building", ["nigerian-studies/04-nation-building"]),
        ("Africa and international organisations", ["nigerian-studies/17-international-organisations"]),
    ],
}


def fill_no_outline_topics():
    """Give each no-outline course its topics: borrowed from its CCMAS twin, or its own list."""
    import importlib.util
    here = pathlib.Path(__file__).resolve().parent
    spec = importlib.util.spec_from_file_location("ccmas_guide", here / "ccmas-guide.py")
    cg = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(cg)
    twins = {c["code"]: c for c in cg.COURSES}
    for c in COURSES:
        if c.get("outline", True) or c.get("topics"):
            continue
        if c["code"] in BORROW:
            # A twin with no topics of its own (e.g. PHY 108, a note) is skipped.
            codes = [t for t in BORROW[c["code"]] if twins.get(t, {}).get("topics")]
            if not codes:
                sys.exit(f"{c['code']} borrows {BORROW[c['code']]}, none with topics")
            c["topics"] = [tp for t in codes for tp in twins[t]["topics"]]
        elif c["code"] in OWN_TOPICS:
            c["topics"] = OWN_TOPICS[c["code"]]


def main():
    fill_no_outline_topics()
    for c in COURSES:
        path = ROOT / SUBJ / (page(c) + ".md")
        path.parent.mkdir(parents=True, exist_ok=True)
        old = path.read_text() if path.exists() else ""
        m = re.search(r"^id:\s*(\S+)\s*$", old, re.M)
        fm = ["---"] + ([f"id: {m.group(1)}"] if m else []) + ["kind: guide", "---", ""]
        L = fm + [f"# {c['code']}: {c['title']}", ""]
        if c.get("outline", True) and not c.get("topics"):
            L += [f"**{c['code']} has no list of topics to study.**", ""]
        elif c.get("outline", True):
            L += [f"**This page is the contents of {c['code']}: every topic in the course outline, the lessons that teach it, and every part of each lesson you read.**", ""]
        elif c.get("topics"):
            L += [f"**This page is the contents of {c['code']}: the topics a course with this name usually covers, the lessons that teach them, and every part of each lesson you read.**", ""]
        else:
            L += [f"**{c['code']} has no course outline in the departmental document. Its details are below.**", ""]
        L += [f"- **Level:** {c['level']} Level, {SEM[c['sem']]}" + (" (a service course for non-engineering departments)" if c.get("service") else ""),
              f"- **Units:** {c['units']}" + (f" ({c['units_note']})" if c.get("units_note") else ""),
              f"- **Status:** {c['status']}"]
        if c.get("prereq"):
            L.append(f"- **Prerequisite:** {c['prereq']}")
        if c.get("subject"):
            p, t = c["subject"]
            L.append(f"- **Where to study it:** the {link(p, t)} subject")
        L.append("")
        if c.get("topics"):
            if c["code"] in MANUAL:
                block = re.search(r"^## Topics\n.*?(?=^## )", old, re.M | re.S)
                if not block:
                    sys.exit(f"{c['code']} is MANUAL but its page has no Topics list to keep")
                for target in re.findall(r"\[\[([^|\]]+)\|", block.group(0)):
                    (anchor(target, "") if "#" in target else link(target, ""))   # still check every link
                L += block.group(0).rstrip("\n").split("\n") + [""]
            else:
                L += ["## Topics", "", INTRO, ""] + contents(c) + [""]
        if c["code"] in PAPERS:
            L += ["## Whole papers and mock exams", "", "For timed practice, sit a whole paper closed-book, then mark it with the worked answers.", ""]
            L += [f"- {link(pp, label) if '#' not in pp else anchor(pp, label)}" for label, pp in PAPERS[c["code"]]]
            L.append("")
        if c.get("note"):
            for p in re.findall(r"\[\[([^|\]]+)", c["note"]):
                if not exists(p) and not p.startswith(SUBJ):
                    missing.append(p)
            L += ["## How the course runs" if c.get("topics") else "## What the course is", "", c["note"], ""]
        L += ["## About this page", "",
              "The details come from the old UNILAG B.Sc. Systems Engineering curriculum. Where one line of the outline named several topics, each one is listed on its own."
              + (" The programme document gives this course no outline, so its topics are the usual ones for a course of this name." if c.get("topics") and not c.get("outline", True) else "")
              + (" The topics are listed in the order you learn them, which is not always the order of the official outline." if c.get("topics") and c.get("outline", True) else "")
              + " A topic whose lesson isn't written yet opens its Coming soon page."
              + (" A topic marked *coming soon* gets its parts listed once its lesson is written." if c.get("topics") else "")
              + (" *(Asked in past papers)* is only shown where a question bank has a question on it." if c["code"] in SUBTOPICS else ""),
              "", f"Back to [[{SUBJ}/index|all courses]].", ""]
        path.write_text(re.sub(r"\n{3,}", "\n\n", "\n".join(L)))

    # the subject index: one `## <Level> · <Semester>` heading per group (EruditeMe uses the
    # last heading above a link as its section), every course a full-path wikilink list item
    levels = sorted({c["level"] for c in COURSES})
    I = ["---", "kind: guide", "---", "", "# Old UNILAG Systems Engineering", "",
         "## What this course guide is", "",
         "**This is a guide to the old B.Sc. Systems Engineering curriculum at the University of Lagos: every course, and every topic in its outline, linked to the lesson in this vault that teaches it.**",
         "",
         "Pick your course below. Its page lists the topics from the departmental course outline, one per line, and each topic opens the lesson that teaches it (the first part, when a topic is split across several lessons). A topic whose lesson isn't written yet opens its Coming soon page.",
         "",
         "This is the old curriculum. Students admitted under the newer COREN-aligned curriculum have a different course list.",
         ""]
    for lv in levels:
        for s_ in (1, 2):
            group = [c for c in COURSES if c["level"] == lv and c["sem"] == s_ and not c.get("service")]
            if group:
                I += [f"## {lv}L · {SEM[s_].capitalize()}", ""]
                I += [f"- [[{SUBJ}/{page(c)}|{c['code']} {c['title']}]]" for c in group] + [""]
    service = [c for c in COURSES if c.get("service")]
    if service:
        I += ["## Service courses for other departments", "",
              "The department teaches these on request to non-engineering students (Building, Quantity Surveying, and Science and Technology Education). They are not part of the Systems Engineering degree.", ""]
        I += [f"- [[{SUBJ}/{page(c)}|{c['code']} {c['title']}]]" for c in service] + [""]
    done = ", ".join(f"{lv}" for lv in levels)
    I += ["## About this guide", "",
          "The course list, units, status and outlines come from the department's programme document for the old curriculum (Section 8, the courses by level, and Section 9, the course content). Lecturers and staff are left out on purpose. "
          + f"Levels in the guide so far: {done}.", ""]
    (ROOT / SUBJ / "index.md").write_text("\n".join(I))

    topics = sum(len(c.get("topics", [])) for c in COURSES)
    nw = sum(1 for c in COURSES for t in c.get("topics", []) if t[1] is None)
    print(f"{len(COURSES)} pages, {topics} topics, {topics-nw} linked, {nw} not written yet")
    if missing:
        print("MISSING:", *sorted(set(missing)), sep="\n  "); sys.exit(1)


if __name__ == "__main__":
    main()
