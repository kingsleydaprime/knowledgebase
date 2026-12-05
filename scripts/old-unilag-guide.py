"""Write the Old UNILAG Systems Engineering course guide: one `kind: guide` page per
course in old-unilag-systems-engineering/<level>l/, plus the subject index, and check
that every link points to a file that exists.

    python3 scripts/old-unilag-guide.py    # run from the vault root

COURSES below is the source of truth for the guide. To add a level, add its courses
(level=400, sem=1 or 2) in reading order, then run this and
`python3 scripts/lesson-ids.py --assign` to give the new pages ids. Existing ids are kept.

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
  # ---------------- 500 Level, first semester ----------------
  dict(level=500, sem=1, code="ECN 451", title="Engineering Economics", units="2", status="Compulsory",
       outline=False, subject=("engineering-economics/index", "Engineering Economics")),
  dict(level=500, sem=1, code="SSG 511", title="Computer Graphics", units="2", status="Compulsory", topics=[
    ("The graphics process", ["computer-graphics/01-introduction-to-computer-graphics"]),
    ("Projective geometry", ["computer-graphics/14-2d-and-3d-transformations-1"]),
    ("Homogeneous coordinates", ["computer-graphics/11-vectors-in-graphics-1"]),
    ("Projective transformations", ["computer-graphics/28-the-transform-pipeline"]),
    ("Line drawing", ["computer-graphics/03-line-drawing-and-antialiasing-1"]),
    ("Surface modelling", ["computer-graphics/26-geometry-and-meshes"]),
    ("Object modelling", ["computer-graphics/26-geometry-and-meshes"]),
    ("Reflectance models", ["computer-graphics/30-shading-and-lighting"]),
    ("Rendering", ["computer-graphics/25-how-rendering-works"]),
    ("Texture mapping", ["computer-graphics/31-textures-and-sampling"]),
    ("Polyhedral representations", ["computer-graphics/26-geometry-and-meshes"]),
    ("Procedural modelling", ["computer-graphics/27-procedural-modelling"]),
    ("3D solid modelling and design", ["engineering-design-and-prototyping/20-cad-and-simulation"]),
    ("Numerical simulation in engineering design", ["engineering-design-and-prototyping/20-cad-and-simulation"]),
    ("Visualisation and simulation of engineering systems", ["computer-graphics/38-comsol-ink-jet-breakup"]),
    ("Autodesk packages", ["engineering-design-and-prototyping/21-cad-packages-autodesk"]),
    ("Adobe packages", ["computer-graphics/39-adobe-graphics-packages"]),
    ("NASTRAN", ["finite-element-method/09-nastran"]),
    ("COMSOL Multiphysics", ["computer-graphics/38-comsol-ink-jet-breakup"]),
  ]),
  dict(level=500, sem=1, code="SSG 513", title="Techniques of Planning and Scheduling", units="2",
       status=f"Elective ({IME})", prereq="SSG 317", topics=[
    ("Project definition", ["planning-and-scheduling/01-what-a-project-is"]),
    ("Work breakdown structure", ["planning-and-scheduling/06-work-breakdown-structure"]),
    ("Scheduling and control models", ["planning-and-scheduling/08-network-diagrams-1"]),
    ("Activity on arrow (AOA)", ["planning-and-scheduling/08-network-diagrams-1"]),
    ("Activity on node (AON)", ["planning-and-scheduling/08-network-diagrams-1"]),
    ("Bar charts", ["planning-and-scheduling/33-bar-charts-line-of-balance-and-time-location-charts"]),
    ("Line of balance", ["planning-and-scheduling/33-bar-charts-line-of-balance-and-time-location-charts"]),
    ("Time and location charts", ["planning-and-scheduling/33-bar-charts-line-of-balance-and-time-location-charts"]),
    ("Allocation of resources", ["planning-and-scheduling/25-resources-1"]),
    ("Optimal schedules", ["planning-and-scheduling/22-crashing-1"]),
    ("Documentation and reporting", ["planning-and-scheduling/34-the-master-schedule"]),
    ("Time and cost control", ["planning-and-scheduling/37-earned-value"]),
    ("Progress monitoring and evaluation", ["planning-and-scheduling/37-earned-value"]),
    ("Computer applications", ["planning-and-scheduling/34-the-master-schedule"]),
  ]),
  dict(level=500, sem=1, code="SSG 515", title="Mechanics and Robotic Systems II", units="3",
       status=f"Elective ({AIM})", prereq="SSG 437", topics=[
    ("Numerical methods for inverse kinematics of manipulators", ["mechatronics/19-numerical-inverse-kinematics"]),
    ("Handling redundancy", ["mechatronics/20-redundancy-and-singularities"]),
    ("Handling singularities", ["mechatronics/20-redundancy-and-singularities"]),
    ("Kinematics of parallel manipulators", ["mechatronics/22-parallel-manipulators"]),
    ("Dynamics of parallel manipulators", ["mechatronics/23-robot-dynamics"]),
    ("Manipulator performance evaluation", ["mechatronics/21-manipulator-performance-evaluation"]),
    ("Manipulator optimisation", ["mechatronics/21-manipulator-performance-evaluation"]),
    ("Multi-fingered hand grasping", ["mechatronics/24-multi-fingered-grasping"]),
    ("Multi-fingered manipulation", ["mechatronics/24-multi-fingered-grasping"]),
    ("Robot compliant motion", ["mechatronics/25-compliant-motion-and-obstacle-avoidance"]),
    ("Robot constrained motion", ["mechatronics/25-compliant-motion-and-obstacle-avoidance"]),
    ("Obstacle avoidance", ["mechatronics/25-compliant-motion-and-obstacle-avoidance"]),
  ]),
  dict(level=500, sem=1, code="SSG 517", title="Systems Simulation II", units="3", status="Compulsory",
       prereq="SSG 437", topics=[
    ("Discrete event simulation", ["systems-simulation/09-discrete-event-simulation"]),
    ("Simulating production systems", ["systems-simulation/25-model-building-1"]),
    ("Simulating service systems", ["systems-simulation/10-queueing-systems-1"]),
    ("Principles of simulation languages", ["systems-simulation/23-gpss-1"]),
    ("GPSS/H", ["systems-simulation/23-gpss-1"]),
    ("SLX", ["systems-simulation/39-slx"]),
    ("Arena", ["systems-simulation/35-arena-1"]),
    ("ProModel", ["systems-simulation/40-promodel"]),
    ("Extend", ["systems-simulation/41-extend"]),
    ("Model validation", ["systems-simulation/31-verification-and-validation-1"]),
    ("Analysis of simulation input data", ["systems-simulation/27-input-analysis-1"]),
    ("Analysis of simulation output data", ["systems-simulation/34-output-analysis"]),
  ]),
  dict(level=500, sem=1, code="SSG 518", title="Artificial Intelligence II", units="2",
       status=f"Elective ({AIM}, with SSG 535 as the alternative)", prereq="SSG 311", topics=[
    ("Search methods in AI problems", ["artificial-intelligence/02-uninformed-search/01-what-search-is"]),
    ("Self-organising systems", ["machine-learning/11-other-architectures/04-self-organising-systems-1"]),
    ("Information theory", ["information-theory/01-what-information-is"]),
    ("Rational decision making", ["machine-learning/11-other-architectures/07-rational-decision-making-1"]),
    ("Pattern recognition", ["machine-learning/06-classical-ml/31-pattern-recognition-1"]),
    ("Parametric and non-parametric training of pattern classifiers",
     ["machine-learning/06-classical-ml/34-parametric-and-non-parametric-classifiers-1"]),
    ("Problem solving", ["artificial-intelligence/01-foundations/08-problem-solving-in-ai"]),
    ("The minimax algorithm", ["artificial-intelligence/04-adversarial-search/02-minimax-1"]),
    ("Alpha-beta pruning", ["artificial-intelligence/04-adversarial-search/05-alpha-beta-pruning-1"]),
    ("Heuristic approaches to state space search", ["artificial-intelligence/03-heuristic-search/01-heuristics-and-heuristic-search"]),
  ]),
  dict(level=500, sem=1, code="SSG 530", title="Final Year Project I", units="3", status="Compulsory",
       note="There are no topics to study. Students, in groups of two to five, carry out a project that "
            "shows principles from courses taken across the degree. The "
            "[[research/index|Research]] subject covers running a study and writing it up."),
  dict(level=500, sem=1, code="SSG 531", title="Control Theory II", units="2", status=f"Elective ({AEMC})", topics=[
    ("The phase plane portrait", ["control-theory/48-phase-plane-1"]),
    ("Linearisation of non-linear second-order systems (Lyapunov's first method)", ["control-theory/50-phase-plane-3"]),
    ("Envelope methods", ["control-theory/60-envelope-methods"]),
    ("The Popov criterion", ["control-theory/59-absolute-stability-2"]),
    ("The circle criterion", ["control-theory/58-absolute-stability-1"]),
    ("Limit cycles", ["control-theory/51-limit-cycles-1"]),
    ("Relaxation oscillations", ["control-theory/53-lienards-equation-and-relaxation-oscillations"]),
    ("Liénard's equation", ["control-theory/53-lienards-equation-and-relaxation-oscillations"]),
    ("Gradient system decomposition", ["control-theory/57-lyapunov-stability-4"]),
  ]),
  dict(level=500, sem=1, code="SSG 532", title="Engineering Design and Prototyping", units="2", status="Compulsory", topics=[
    ("A holistic view of engineering design", ["engineering-design-and-prototyping/01-introduction-to-engineering-design-and-prototyping"]),
    ("Conceiving a design", ["engineering-design-and-prototyping/08-concept-generation-1"]),
    ("Designing a system component", ["engineering-design-and-prototyping/02-the-design-process"]),
    ("Manufacturing", ["engineering-design-and-prototyping/34-manufacturing-processes"]),
    ("Testing", ["engineering-design-and-prototyping/27-prototyping-and-testing-protocols"]),
    ("Rapid prototyping", ["engineering-design-and-prototyping/28-rapid-prototyping"]),
    ("Hand sketching", ["engineering-design-and-prototyping/09-concept-generation-2"]),
    ("CAD modelling", ["engineering-design-and-prototyping/20-cad-and-simulation"]),
    ("CAE analysis", ["engineering-design-and-prototyping/20-cad-and-simulation"]),
    ("CAM programming", ["engineering-design-and-prototyping/29-cam-programming"]),
    ("CNC machining", ["engineering-design-and-prototyping/28-rapid-prototyping"]),
    ("Design requirements and constraints", ["engineering-design-and-prototyping/06-requirements-and-requirement-writing"]),
    ("Verifying requirements by structural testing", ["engineering-design-and-prototyping/33-verification-validation-and-testing"]),
    ("Design iteration", ["engineering-design-and-prototyping/14-concept-refinement"]),
    ("Multi-objective design optimisation", ["engineering-design-and-prototyping/22-multi-objective-design-optimisation"]),
    ("Human creativity in design", ["engineering-design-and-prototyping/39-design-thinking"]),
  ],
       note="Students work in teams of two to three. In phase one each team designs, builds and tests a "
            "structural component to a set of requirements. In phase two it optimises that design with "
            "structural analysis software, using the phase-one prototype as the baseline."),
  dict(level=500, sem=1, code="SSG 533", title="Computational Methods I", units="3", status=f"Elective ({AEMC})",
       units_note="The level table gives 3 units; the course outline gives 2.", topics=[
    ("The finite element method", ["continuum-mechanics/13-computational-methods-and-fem"]),
    ("Beam elements", ["finite-element-method/03-beam-elements"]),
    ("Truss elements", ["finite-element-method/02-truss-elements"]),
    ("Systems of ordinary differential equations in a finite element formulation", ["finite-element-method/06-odes-in-a-finite-element-formulation"]),
    ("Static analysis of complex structures", ["finite-element-method/05-static-analysis-of-complex-structures"]),
    ("Dynamic analysis of complex structures", ["finite-element-method/07-dynamic-analysis-of-complex-structures"]),
    ("Rigid elements in an elastic environment", ["finite-element-method/04-rigid-elements-in-an-elastic-environment"]),
  ]),
  dict(level=500, sem=1, code="SSG 535", title="Introduction to Machine Learning", units="2",
       status=f"Elective ({AIM}, with SSG 518 as the alternative)", topics=[
    ("Decision trees", ["machine-learning/06-classical-ml/08-decision-trees-1"]),
    ("Bayesian networks", ["machine-learning/06-classical-ml/20-bayesian-networks-1"]),
    ("Instance-based learning", ["machine-learning/06-classical-ml/01-k-nearest-neighbours-1"]),
    ("Kernel machines", ["machine-learning/06-classical-ml/24-kernel-machines-1"]),
    ("Clustering", ["machine-learning/06-classical-ml/26-clustering-1"]),
    ("Inductive logic programming", ["machine-learning/06-classical-ml/30-inductive-logic-programming"]),
    ("Evaluation", ["machine-learning/05-model-evaluation/01-evaluation-metrics-1"]),
    ("Examples from language understanding", ["machine-learning/10-sequence-models-and-nlp/01-nlp-and-embeddings"]),
    ("Examples from vision", ["machine-learning/09-computer-vision/01-cnns"]),
  ]),
  dict(level=500, sem=1, code="SSG 537", title="Human Factors Engineering and Ergonomics", units="3",
       status=f"Elective ({IME})",
       units_note="The level table gives 3 units; the course outline gives 2.", topics=[
    ("What ergonomics is", ["human-factors-and-ergonomics/01-what-ergonomics-is"]), ("The history of ergonomics", ["human-factors-and-ergonomics/01-what-ergonomics-is"]), ("The benefits of ergonomics", ["human-factors-and-ergonomics/01-what-ergonomics-is"]),
    ("The scientific foundation of ergonomics", ["human-factors-and-ergonomics/02-the-science-behind-ergonomics"]), ("The principles of ergonomics", ["human-factors-and-ergonomics/02-the-science-behind-ergonomics"]),
    ("Designing human-work systems", ["human-factors-and-ergonomics/03-designing-human-work-and-human-technology-systems"]), ("Designing human-technology systems", ["human-factors-and-ergonomics/03-designing-human-work-and-human-technology-systems"]),
    ("Work method analysis", ["human-factors-and-ergonomics/04-work-method-analysis"]), ("Developing time standards", ["human-factors-and-ergonomics/06-time-standards"]),
    ("Manual work design", ["human-factors-and-ergonomics/07-designing-manual-work"]), ("Workstation design", ["human-factors-and-ergonomics/08-workstation-design"]), ("Equipment design", ["human-factors-and-ergonomics/09-equipment-tool-and-control-design"]),
    ("Tool design", ["human-factors-and-ergonomics/09-equipment-tool-and-control-design"]), ("Control design", ["human-factors-and-ergonomics/09-equipment-tool-and-control-design"]),
    ("Noise", ["human-factors-and-ergonomics/10-work-environment-1"]), ("Illumination", ["human-factors-and-ergonomics/11-work-environment-2"]), ("Climate", ["human-factors-and-ergonomics/12-work-environment-3"]), ("Ventilation", ["human-factors-and-ergonomics/12-work-environment-3"]),
    ("Vibration", ["human-factors-and-ergonomics/10-work-environment-1"]), ("Radiation", ["human-factors-and-ergonomics/13-work-environment-4"]), ("Chemical substances", ["human-factors-and-ergonomics/13-work-environment-4"]),
    ("Occupational health and safety", ["human-factors-and-ergonomics/14-occupational-health-and-safety"]),
    ("Information coding", ["human-factors-and-ergonomics/15-cognitive-work-design-1"]), ("Display design", ["human-factors-and-ergonomics/15-cognitive-work-design-1"]), ("Human-computer interaction", ["human-factors-and-ergonomics/16-cognitive-work-design-2"]),
    ("User experience", ["human-factors-and-ergonomics/16-cognitive-work-design-2"]),
    ("Time and motion studies", ["human-factors-and-ergonomics/05-time-and-motion-studies"]), ("Shiftwork", ["human-factors-and-ergonomics/17-shiftwork-and-working-hours"]), ("Working hours", ["human-factors-and-ergonomics/17-shiftwork-and-working-hours"]),
    ("Problem-solving tools", ["human-factors-and-ergonomics/18-ergonomics-problem-solving-tools"]), ("Consumer product design for a global market", ["human-factors-and-ergonomics/19-designing-products-for-a-global-market"]),
    ("Human factors and user desires across cultures", ["human-factors-and-ergonomics/19-designing-products-for-a-global-market"]),
    ("Visual inspection", ["human-factors-and-ergonomics/20-visual-inspection-and-industrial-applications"]), ("Other industrial applications", ["human-factors-and-ergonomics/20-visual-inspection-and-industrial-applications"]),
  ]),
  # ---------------- 500 Level, second semester ----------------
  dict(level=500, sem=2, code="CIL 524", title="Introduction to Engineering Contract", units="1", status="Compulsory",
       outline=False),
  dict(level=500, sem=2, code="BUS 430", title="Management for Engineers", units="1", status="Compulsory",
       outline=False),
  dict(level=500, sem=2, code="SSG 521", title="Engineering Project Handling", units="1", status="Elective", topics=[
    ("Introduction to project management", ["planning-and-scheduling/01-what-a-project-is"]),
    ("Organisation strategy", ["planning-and-scheduling/02-the-project-environment"]),
    ("Project selection", ["planning-and-scheduling/32-project-scoring-models"]),
    ("The PMT tool", ["planning-and-scheduling/36-the-pmt-tool"]),
    ("MS Project", ["planning-and-scheduling/35-ms-project"]),
    ("Project management organisation", ["planning-and-scheduling/02-the-project-environment"]),
    ("Project definition", ["planning-and-scheduling/01-what-a-project-is"]),
    ("Project time estimation", ["planning-and-scheduling/17-pert-1"]),
    ("Project cost estimation", ["engineering-economics/19-cost-estimation-1"]),
    ("Developing a project plan", ["planning-and-scheduling/04-pmbok-1"]),
    ("Risk management", ["planning-and-scheduling/07-rolling-wave-planning-and-reserves"]),
    ("Resource scheduling", ["planning-and-scheduling/25-resources-1"]),
    ("Reducing project lead time", ["planning-and-scheduling/22-crashing-1"]),
    ("Leadership and project management", ["planning-and-scheduling/38-leadership-and-project-management"]),
    ("Managing project teams", ["planning-and-scheduling/39-managing-project-teams"]),
    ("Partnering", ["planning-and-scheduling/40-partnering"]),
    ("Monitoring progress", ["planning-and-scheduling/37-earned-value"]),
    ("Project closure", ["planning-and-scheduling/41-project-closure"]),
  ]),
  dict(level=500, sem=2, code="SSG 522", title="Systems Analysis and Dynamics", units="2", status="Compulsory", topics=[
    ("Dynamic system variables", ["control-theory/03-modelling-1"]),
    ("The fundamental postulates of systems analysis", ["systems-engineering/02-the-postulates-of-systems-analysis"]),
    ("Information", ["information-theory/01-what-information-is"]),
    ("Signals", ["digital-signal-processing/01-signals-and-systems"]),
    ("Feedback", ["control-theory/01-what-control-theory-is-1"]),
    ("Representing a system model", ["control-theory/08-block-diagrams-1"]),
    ("Relationships between a model's variables", ["mechatronics/09-mechanical-system-elements"]),
    ("Writing the equations of a dynamic model network", ["mechatronics/10-translational-systems"]),
    ("Solving system equations analytically", ["control-theory/13-time-response-1"]),
    ("Free response of linear systems", ["control-theory/13-time-response-1"]),
    ("Forced response of linear systems", ["control-theory/13-time-response-1"]),
    ("Parameter variation and system changes", ["control-theory/19-sensitivity-to-parameter-changes"]),
  ]),
  dict(level=500, sem=2, code="SSG 523", title="Computational Methods II", units="3", status=f"Elective ({AEMC})",
       units_note="The level table gives 3 units; the course outline gives 2.", topics=[
    ("Solid modelling", ["engineering-design-and-prototyping/20-cad-and-simulation"]),
    ("Finite element analysis of 1D, 2D and 3D structures", ["continuum-mechanics/13-computational-methods-and-fem"]),
    ("Finite element analysis of fluids", ["continuum-mechanics/11-viscous-fluids-and-navier-stokes"]),
    ("Finite element analysis of heat transfer", ["finite-element-method/08-fea-of-heat-transfer"]),
    ("Using finite element software", ["computer-graphics/38-comsol-ink-jet-breakup"]),
  ]),
  dict(level=500, sem=2, code="SSG 524", title="Automated Reasoning", units="2", status=f"Elective ({AIM})", topics=[
    ("Representing knowledge", ["artificial-intelligence/06-logic-and-knowledge/01-representing-knowledge"]),
    ("Reasoning with knowledge", ["artificial-intelligence/06-logic-and-knowledge/03-reasoning-with-knowledge"]),
    ("The case for logic", ["artificial-intelligence/06-logic-and-knowledge/02-the-case-for-logic"]),
    ("Logic programming", ["artificial-intelligence/06-logic-and-knowledge/04-logic-programming"]),
    ("Prolog", ["artificial-intelligence/06-logic-and-knowledge/05-prolog"]),
    ("Lisp", ["artificial-intelligence/06-logic-and-knowledge/07-lisp"]),
    ("AI applications of logic programming", ["artificial-intelligence/06-logic-and-knowledge/06-ai-applications-of-logic-programming"]),
    ("Expert systems", ["artificial-intelligence/01-foundations/06-history-of-ai-2"]),
    ("Implementing an expert system", ["artificial-intelligence/06-logic-and-knowledge/08-implementing-expert-systems"]),
    ("Planning", ["artificial-intelligence/07-planning/01-planning"]),
    ("Natural language processing", ["machine-learning/10-sequence-models-and-nlp/01-nlp-and-embeddings"]),
    ("Machine learning", ["machine-learning/01-foundations-of-ml/01-what-is-ai"]),
  ]),
  dict(level=500, sem=2, code="SSG 525", title="Facility Planning", units="2", status=f"Elective ({IME})", topics=[
    ("Facility location", ["operations-research/07-integer-programming"]),
    ("Facility layout", ["facility-planning/02-facility-layout"]),
    ("Material handling systems design", ["facility-planning/03-material-handling-systems-design"]),
    ("Analytical solution procedures for layout", ["facility-planning/04-analytical-layout-procedures"]),
    ("Computerised layout approaches", ["facility-planning/05-computerised-layout-approaches"]),
  ]),
  dict(level=500, sem=2, code="SSG 526", title="Mechanics of the Continua", units="2", status=f"Elective ({AEMC})", topics=[
    ("Tensors in different coordinate systems", ["continuum-mechanics/02-index-notation-and-tensors"]),
    ("Analysis of stress", ["continuum-mechanics/05-stress"]),
    ("Analysis of deformation", ["continuum-mechanics/03-kinematics-of-deformation"]),
    ("Eulerian and Lagrangian descriptions", ["continuum-mechanics/03-kinematics-of-deformation"]),
    ("The basic physical laws of a moving continuum", ["continuum-mechanics/06-conservation-laws"]),
  ]),
  dict(level=500, sem=2, code="SSG 527", title="Control of Robots and Human Arms", units="2",
       status=f"Elective ({AIM}, with SSG 528 as the alternative)", topics=[
    ("Robot actuation", ["robotics/03-actuators-and-motion"]),
    ("Robot arm design", ["mechatronics/17-serial-and-parallel-manipulators"]),
    ("Identifying actuator dynamics", ["robotics/08-dynamics"]),
    ("Identifying joint dynamics", ["robotics/08-dynamics"]),
    ("Kinematic calibration", ["robotics/09-kinematic-calibration"]),
    ("Inertial parameter estimation", ["robotics/08-dynamics"]),
    ("Model-based position control", ["robotics/08-dynamics"]),
    ("Model-based force control", ["robotics/08-dynamics"]),
    ("Human operator dynamics", ["robotics/11-human-operator-dynamics"]),
    ("Teleoperation", ["robotics/10-robot-control"]),
  ]),
  dict(level=500, sem=2, code="SSG 528", title="Manufacturing Systems Automation", units="2",
       status=f"Elective ({AEMC}; {IME}; {AIM}, with SSG 527 as the alternative)", topics=[
    ("Numerical control (NC)", ["manufacturing-systems-automation/02-numerical-control"]),
    ("Computer numerical control (CNC)", ["engineering-design-and-prototyping/28-rapid-prototyping"]),
    ("Direct numerical control (DNC)", ["manufacturing-systems-automation/03-direct-numerical-control"]),
    ("Robotics in manufacturing", ["robotics/01-what-robotics-actually-is"]),
    ("Materials handling", ["manufacturing-systems-automation/04-materials-handling"]),
    ("Group technology", ["manufacturing-systems-automation/05-group-technology"]),
    ("Flexible manufacturing systems", ["manufacturing-systems-automation/06-flexible-manufacturing-systems"]),
    ("Process planning and control", ["manufacturing-systems-automation/07-process-planning-and-control"]),
    ("Computer integrated manufacturing (CIM)", ["manufacturing-systems-automation/08-computer-integrated-manufacturing"]),
  ]),
  dict(level=500, sem=2, code="SSG 529", title="Systems Animation", units="3", status=f"Elective ({IME})", topics=[
    ("Procedural modelling", ["computer-graphics/27-procedural-modelling"]),
    ("Animation", ["computer-graphics/34-animation-and-simulation"]),
    ("Using animation software", ["systems-simulation/43-animation-software"]),
    ("Proof Animation", ["systems-simulation/44-proof-animation"]),
    ("Animating systems models", ["systems-simulation/42-animating-simulation-models"]),
  ]),
  dict(level=500, sem=2, code="SSG 542", title="Image Processing", units="3", status=f"Elective ({AIM})",
       units_note="The course outline lists this course as SSG 512.", topics=[
    ("The psychophysics of vision", ["image-processing/02-the-psychophysics-of-vision"]),
    ("Properties of images", ["image-processing/03-properties-of-images"]),
    ("Sampling images", ["digital-signal-processing/02-sampling-and-aliasing"]),
    ("Digitising images", ["image-processing/04-digitising-images"]),
    ("Displaying images", ["computer-graphics/02-graphics-systems-and-display-hardware"]),
    ("Geometric processing", ["image-processing/05-geometric-processing"]),
    ("Algebraic processing", ["image-processing/06-algebraic-processing"]),
    ("Spatial filtering", ["image-processing/07-spatial-filtering"]),
    ("Image coding", ["information-theory/03-source-coding-and-compression"]),
    ("Image transmission", ["information-theory/05-channel-capacity-and-noise"]),
    ("Binary image analysis", ["image-processing/08-binary-image-analysis"]),
    ("Segmentation", ["image-processing/09-segmentation"]),
    ("Describing lines and shapes", ["image-processing/10-describing-lines-and-shapes"]),
    ("Representation", ["image-processing/11-representation"]),
    ("Software and hardware systems", ["image-processing/13-image-processing-software-and-hardware"]),
    ("Applications", ["machine-learning/09-computer-vision/01-cnns"]),
    ("Scene analysis", ["image-processing/12-scene-analysis"]),
  ]),
  dict(level=500, sem=2, code="SSG 549", title="Systems Reliability and Maintainability", units="2", status="Compulsory", topics=[
    ("Deterministic reliability", ["reliability-engineering/02-deterministic-reliability"]),
    ("The Arrhenius model", ["reliability-engineering/03-the-arrhenius-model"]),
    ("Failure mechanisms", ["continuum-mechanics/12-failure-and-yield"]),
    ("Screening", ["reliability-engineering/04-screening"]),
    ("Statistical reliability", ["engineering-design-and-prototyping/31-reliability"]),
    ("Operational reliability", ["engineering-design-and-prototyping/31-reliability"]),
    ("Reliability quantities and derived quantities", ["engineering-design-and-prototyping/31-reliability"]),
    ("The negative exponential distribution", ["systems-simulation/28-input-analysis-2"]),
    ("The normal distribution", ["systems-simulation/28-input-analysis-2"]),
    ("The lognormal distribution", ["systems-simulation/28-input-analysis-2"]),
    ("The Weibull distribution", ["systems-simulation/28-input-analysis-2"]),
    ("The gamma distribution", ["systems-simulation/28-input-analysis-2"]),
    ("Life distribution measurements", ["reliability-engineering/05-life-distribution-measurements"]),
    ("Reliability models", ["engineering-design-and-prototyping/31-reliability"]),
    ("Non-maintained systems", ["reliability-engineering/06-non-maintained-systems"]),
    ("Maintained systems", ["reliability-engineering/07-maintained-systems"]),
    ("Evaluation methods", ["reliability-engineering/08-reliability-evaluation-methods"]),
  ]),
  dict(level=500, sem=2, code="SSG 560", title="Final Year Project II", units="3", status="Compulsory",
       note="There are no topics to study. This is the second half of the project started in "
            "[[old-unilag-systems-engineering/500l/ssg-530-final-year-project-i|SSG 530]]."),
]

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

SEM = {1: "first semester", 2: "second semester"}
def page(c):
    return f"{c['level']}l/{slug(c)}"

for c in COURSES:
    path = ROOT / SUBJ / (page(c) + ".md")
    path.parent.mkdir(parents=True, exist_ok=True)
    old = path.read_text() if path.exists() else ""
    m = re.search(r"^id:\s*(\S+)\s*$", old, re.M)
    fm = ["---"] + ([f"id: {m.group(1)}"] if m else []) + ["kind: guide", "---", ""]
    L = fm + [f"# {c['code']}: {c['title']}", ""]
    if c.get("outline", True):
        L += [f"**This page lists every topic in {c['code']}'s course outline, and each topic links to the lesson that teaches it.**", ""]
    else:
        L += [f"**{c['code']} has no course outline in the departmental document, so this page only gives its details.**", ""]
    L += [f"- **Level:** {c['level']} Level, {SEM[c['sem']]}",
          f"- **Units:** {c['units']}" + (f" ({c['units_note']})" if c.get("units_note") else ""),
          f"- **Status:** {c['status']}"]
    if c.get("prereq"):
        L.append(f"- **Prerequisite:** {c['prereq']}")
    if c.get("subject"):
        p, t = c["subject"]
        L.append(f"- **Where to study it:** the {link(p, t)} subject")
    L.append("")
    if c.get("topics"):
        L += ["## Topics", ""]
        for i, (t, ps) in enumerate(c["topics"], 1):
            if ps is None:
                L.append(f"{i}. {t} (not written yet)")
            elif len(ps) == 1:
                L.append(f"{i}. {link(ps[0], t)}")
            else:
                L.append(f"{i}. {t}: " + ", ".join(link(p, f'part {j}') for j, p in enumerate(ps, 1)))
        L.append("")
    if c.get("note"):
        for p in re.findall(r"\[\[([^|\]]+)", c["note"]):
            if not exists(p) and not p.startswith(SUBJ):
                missing.append(p)
        L += ["## How the course runs" if c.get("topics") else "## What the course is", "", c["note"], ""]
    L += ["## About this page", "",
          "The details come from the old UNILAG B.Sc. Systems Engineering curriculum. Where one line of the outline named several topics, each one is listed on its own. A topic marked *not written yet* has no lesson in the vault yet.",
          "", f"Back to [[{SUBJ}/index|all courses]].", ""]
    path.write_text("\n".join(L))

# the subject index: one `## <Level> · <Semester>` heading per group (EruditeMe uses the
# last heading above a link as its section), every course a full-path wikilink list item
levels = sorted({c["level"] for c in COURSES})
I = ["---", "kind: guide", "---", "", "# Old UNILAG Systems Engineering", "",
     "## What this course guide is", "",
     "**This is a guide to the old B.Sc. Systems Engineering curriculum at the University of Lagos: every course, and every topic in its outline, linked to the lesson in this vault that teaches it.**",
     "",
     "Pick your course below. Its page lists the topics from the departmental course outline, one per line, and each topic opens the lesson that teaches it (the first part, when a topic is split across several lessons). Topics marked *not written yet* have no lesson here yet.",
     "",
     "This is the old curriculum. Students admitted under the newer COREN-aligned curriculum have a different course list.",
     ""]
for lv in levels:
    for s_ in (1, 2):
        group = [c for c in COURSES if c["level"] == lv and c["sem"] == s_]
        if group:
            I += [f"## {lv} Level · {SEM[s_].capitalize()}", ""]
            I += [f"- [[{SUBJ}/{page(c)}|{c['code']} {c['title']}]]" for c in group] + [""]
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
