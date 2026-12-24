---
id: 1d3830be-98ae-43de-9164-9d6a21cbce7f
kind: guide
---

# SSG 515: Mechanics and Robotic Systems II

**This page is the contents of SSG 515: every topic in the course outline, the lessons that teach it, and every part of each lesson you read.**

- **Level:** 500 Level, first semester
- **Units:** 3
- **Status:** Elective (Artificial Intelligence and Mechatronics)
- **Prerequisite:** SSG 437

## Topics

Read the topics in order. Under each topic is every part you read, in the order the lessons teach it, and each one links straight to it. Where a line says *worked examples*, start at the first one and work through them all.

1. **[[mechatronics/31-numerical-inverse-kinematics|Numerical methods for inverse kinematics of manipulators]]**
   - [[mechatronics/31-numerical-inverse-kinematics#The Jacobian|The Jacobian]] *(asked in past papers)*
   - [[mechatronics/31-numerical-inverse-kinematics#When the Jacobian is singular|When the Jacobian is singular]] *(asked in past papers)*
   - [[mechatronics/31-numerical-inverse-kinematics#Worked example 1: the Jacobian at a bent pose|Worked example 1: the Jacobian at a bent pose]]
   - [[mechatronics/31-numerical-inverse-kinematics#The universal loop|The universal loop]]
   - [[mechatronics/31-numerical-inverse-kinematics#Method 1: Newton–Raphson|Newton–Raphson]] *(asked in past papers)*
   - [[mechatronics/31-numerical-inverse-kinematics#Method 2: Jacobian transpose|Method 2: Jacobian transpose]]
   - [[mechatronics/31-numerical-inverse-kinematics#Method 3: Jacobian pseudoinverse|Method 3: Jacobian pseudoinverse]]
   - [[mechatronics/31-numerical-inverse-kinematics#Method 4: damped least squares|Method 4: damped least squares]]
   - [[mechatronics/31-numerical-inverse-kinematics#Worked example 3: one DLS step (sane sizes, by construction)|Worked example 3: one DLS step (sane sizes, by construction)]]
   - [[mechatronics/31-numerical-inverse-kinematics#The four methods side by side|Jacobian transpose, pseudoinverse and damped least squares]] *(asked in past papers)*
   - [[mechatronics/31-numerical-inverse-kinematics#Exam Q5: check reachability first|Check reachability first]] *(asked in past papers)*
   - [[mechatronics/31-numerical-inverse-kinematics#Exam Q5: iteration 1|Exam Q5: iteration 1]]
   - [[mechatronics/31-numerical-inverse-kinematics#Exam Q5: iteration 2 check|Exam Q5: iteration 2 check]]
   - [[mechatronics/31-numerical-inverse-kinematics#Worked example 2: one transpose step, fresh arm|Worked example 2: one transpose step, fresh arm]]
   - [[mechatronics/31-numerical-inverse-kinematics#How the methods compare on the exam arm|How the methods compare on the exam arm]]
   - [[mechatronics/31-numerical-inverse-kinematics#Newton–Raphson from a singular start|Newton–Raphson from a singular start]]
   - [[mechatronics/31-numerical-inverse-kinematics#Newton–Raphson when it behaves|Newton–Raphson when it behaves]]
   - [[mechatronics/31-numerical-inverse-kinematics#Redundant arms and the pseudoinverse|Redundant arms and the pseudoinverse]]
   - [[mechatronics/31-numerical-inverse-kinematics#Worked example 4: one pseudoinverse step (redundant arm, sane start)|Worked example 4: one pseudoinverse step (redundant arm, sane start)]]
   - [[mechatronics/31-numerical-inverse-kinematics#The Newton–Raphson loop in MATLAB|The Newton–Raphson loop in MATLAB]]
   - [[mechatronics/31-numerical-inverse-kinematics#Limits: iteration is a promise with conditions|Limits: iteration is a promise with conditions]]
2. **[[mechatronics/32-redundancy-and-singularities|Handling redundancy]]**
   - [[mechatronics/32-redundancy-and-singularities#Redundancy and its degree|Redundancy and its degree]]
   - [[mechatronics/32-redundancy-and-singularities#Worked example 1: degrees of redundancy, fresh cases|Worked example 1: degrees of redundancy, fresh cases]]
   - [[mechatronics/32-redundancy-and-singularities#The six benefits of redundancy|The benefits of redundancy]]
   - [[mechatronics/32-redundancy-and-singularities#The two types of redundancy|The two types of redundancy]]
   - [[mechatronics/32-redundancy-and-singularities#Worked example: the stretched three-link arm|Worked example: the stretched three-link arm]]
   - [[mechatronics/32-redundancy-and-singularities#Why the stretched arm is singular|Why the stretched arm is singular]]
   - [[mechatronics/32-redundancy-and-singularities#Worked example 2: manipulability near the stretched pose|Worked example 2: manipulability near the stretched pose]]
   - [[mechatronics/32-redundancy-and-singularities#Strategy 1: optimisation|Strategy 1: optimisation]]
   - [[mechatronics/32-redundancy-and-singularities#Strategy 2: null-space projection|Null-space projection]]
   - [[mechatronics/32-redundancy-and-singularities#What goes in the null space|What goes in the null space]]
   - [[mechatronics/32-redundancy-and-singularities#Worked example 3: projecting a joint motion into the null space|Worked examples]] (2)
3. **[[mechatronics/32-redundancy-and-singularities|Handling singularities]]**
   - [[mechatronics/32-redundancy-and-singularities#The singularity condition|The singularity condition]]
   - [[mechatronics/32-redundancy-and-singularities#The four types of singularity|The four types of singularity]]
   - [[mechatronics/32-redundancy-and-singularities#Worked example: the stretched three-link arm|Worked example: the stretched three-link arm]]
   - [[mechatronics/32-redundancy-and-singularities#Why the stretched arm is singular|Why the stretched arm is singular]]
   - [[mechatronics/32-redundancy-and-singularities#Measuring how close you are: manipulability|Manipulability]]
   - [[mechatronics/32-redundancy-and-singularities#Worked example 2: manipulability near the stretched pose|Worked example 2: manipulability near the stretched pose]]
   - [[mechatronics/32-redundancy-and-singularities#Strategy 1: optimisation|Strategy 1: optimisation]]
   - [[mechatronics/32-redundancy-and-singularities#What goes in the null space|What goes in the null space]]
   - [[mechatronics/32-redundancy-and-singularities#Worked example 3: projecting a joint motion into the null space|Worked examples]] (2)
   - [[mechatronics/32-redundancy-and-singularities#Strategy 3: singularity avoidance|Singularity avoidance]]
   - [[mechatronics/32-redundancy-and-singularities#The tutorial questions|The tutorial questions]]
   - [[mechatronics/32-redundancy-and-singularities#Limits: index numbers, honest scope|Limits: index numbers, honest scope]]
4. **[[mechatronics/33-manipulator-performance-evaluation|Manipulator performance evaluation]]**
   - [[mechatronics/33-manipulator-performance-evaluation#Workspace bounds|Workspace bounds]]
   - [[mechatronics/33-manipulator-performance-evaluation#Worked example 1: workspace bound for a fresh arm|Worked example 1: workspace bound for a fresh arm]]
   - [[mechatronics/33-manipulator-performance-evaluation#A single pose is a point, not a volume|A single pose is a point, not a volume]]
   - [[mechatronics/33-manipulator-performance-evaluation#Worked example 2: one pose under the absolute-angle convention|Worked example 2: one pose under the absolute-angle convention]]
   - [[mechatronics/33-manipulator-performance-evaluation#Estimating the workspace numerically|Estimating the workspace numerically]]
   - [[mechatronics/33-manipulator-performance-evaluation#A better estimate: link by link|A better estimate: link by link]]
   - [[mechatronics/33-manipulator-performance-evaluation#Joint performance index|Joint performance index]]
   - [[mechatronics/33-manipulator-performance-evaluation#Worked example 3: JPI ranking, fresh joints|Worked example 3: JPI ranking, fresh joints]]
   - [[mechatronics/33-manipulator-performance-evaluation#Manipulability at a pose|Manipulability at a pose]]
   - [[mechatronics/33-manipulator-performance-evaluation#Worked example 4: manipulability at a fresh pose|Worked example 4: manipulability at a fresh pose]]
5. **[[mechatronics/33-manipulator-performance-evaluation|Manipulator optimisation]]**
   - [[mechatronics/33-manipulator-performance-evaluation#A task-based index and error propagation|A task-based index]]
   - [[mechatronics/33-manipulator-performance-evaluation#Worked example 5: error propagation, root-sum-square vs worst case|Worked example 5: error propagation, root-sum-square vs worst case]]
   - [[mechatronics/33-manipulator-performance-evaluation#Using the indices to improve a design|Using the indices to improve a design]]
   - [[mechatronics/33-manipulator-performance-evaluation#Limits: indices compare, they do not certify|Limits: indices compare, they do not certify]]
6. **[[mechatronics/34-parallel-manipulators|Kinematics of parallel manipulators]]**
   - [[mechatronics/34-parallel-manipulators#What changes from serial to parallel|Serial against parallel]]
   - [[mechatronics/34-parallel-manipulators#The course's three-legged model|The course's three-legged model]]
   - [[mechatronics/34-parallel-manipulators#What the course's model leaves out|What the course's model leaves out]]
   - [[mechatronics/34-parallel-manipulators#Forward kinematics, leg by leg|Forward kinematics, leg by leg]]
   - [[mechatronics/34-parallel-manipulators#Forward kinematics: the platform estimate|Forward kinematics: the platform estimate]]
   - [[mechatronics/34-parallel-manipulators#Worked example 1: FK centroid, fresh pose|Worked example 1: FK centroid, fresh pose]]
   - [[mechatronics/34-parallel-manipulators#Inverse kinematics, leg by leg|Forward and inverse kinematics, leg by leg]] *(asked in past papers)*
   - [[mechatronics/34-parallel-manipulators#Worked example 2: IK to a fresh target|Worked example 2: IK to a fresh target]]
   - [[mechatronics/34-parallel-manipulators#The Jacobian of the legs|The Jacobian of the legs]] *(asked in past papers)*
   - [[mechatronics/34-parallel-manipulators#Joint velocities: the minimum-norm solution|Joint velocities]] *(asked in past papers)*
   - [[mechatronics/34-parallel-manipulators#Worked example 3: one Jacobian column and the determinant|Worked example 3: one Jacobian column and the determinant]]
   - [[mechatronics/34-parallel-manipulators#Exam Q4: the Jacobian and its health|Exam Q4: the Jacobian and its health]]
   - [[mechatronics/34-parallel-manipulators#Exam Q4: the joint velocities|Exam Q4: the joint velocities]]
   - [[mechatronics/34-parallel-manipulators#Tutorial Q3: moving to a new target|Tutorial Q3: moving to a new target]]
   - [[mechatronics/34-parallel-manipulators#The two types of singularity|The two types of singularity]]
   - [[mechatronics/34-parallel-manipulators#Limits: the teaching model, stated plainly|Limits: the teaching model, stated plainly]]
7. **[[mechatronics/35-robot-dynamics|Dynamics of parallel manipulators]]**
   - [[mechatronics/35-robot-dynamics#The Newton–Euler method|The Newton–Euler method]]
   - [[mechatronics/35-robot-dynamics#The Lagrangian method|The Lagrangian method]]
   - [[mechatronics/35-robot-dynamics#The one-link arm|The one-link arm]]
   - [[mechatronics/35-robot-dynamics#Worked example: the one-link arm's equation|Worked examples]] (2)
   - [[mechatronics/35-robot-dynamics#Making it first order: the state variables|Making it first order: the state variables]]
   - [[mechatronics/35-robot-dynamics#Linearising about the hanging position|Linearising about the hanging position]]
   - [[mechatronics/35-robot-dynamics#The state-space form|The state-space form]]
   - [[mechatronics/35-robot-dynamics#Worked example 2: state-space numbers for a heavier, longer rod|Worked example 2: state-space numbers for a heavier, longer rod]]
   - [[mechatronics/35-robot-dynamics#How good is the linear model?|How good is the linear model?]]
   - [[mechatronics/35-robot-dynamics#The two-link arm, drawn|The two-link arm, drawn]]
   - [[mechatronics/35-robot-dynamics#The two-link arm by Lagrange|The two-link arm by Lagrange]]
   - [[mechatronics/35-robot-dynamics#Worked example 4: evaluating the two-link equations at an instant|Worked example 4: evaluating the two-link equations at an instant]]
   - [[mechatronics/35-robot-dynamics#Torques to hold a load: τ = JᵀF|Torques to hold a load]]
   - [[mechatronics/35-robot-dynamics#Worked example 3: τ = JᵀF with a zero shoulder (fresh force)|Worked example 3: τ = JᵀF with a zero shoulder (fresh force)]]
   - [[mechatronics/35-robot-dynamics#The appendix code|The appendix code]]
   - [[mechatronics/35-robot-dynamics#Why dynamics is hard in practice|Why dynamics is hard in practice]]
   - [[mechatronics/35-robot-dynamics#Limits: models with stated reach|Limits: models with stated reach]]
8. **[[mechatronics/36-multi-fingered-grasping|Multi-fingered hand grasping]]**
   - [[mechatronics/36-multi-fingered-grasping#Friction: why squeezing holds things up|Friction]]
   - [[mechatronics/36-multi-fingered-grasping#Worked example 1: squeeze for a heavier object|Worked example 1: squeeze for a heavier object]]
   - [[mechatronics/36-multi-fingered-grasping#Equilibrium of the grasped object|Equilibrium of the grasped object]]
   - [[mechatronics/36-multi-fingered-grasping#Force closure and form closure|Force closure and form closure]]
   - [[mechatronics/36-multi-fingered-grasping#The tutorial's simple measures|The tutorial's simple measures]]
   - [[mechatronics/36-multi-fingered-grasping#Tutorial Q1: three fingers, torque test|Tutorial Q1: three fingers, torque test]]
   - [[mechatronics/36-multi-fingered-grasping#Worked example 2: finger-torque test, a fresh fail case|Worked example 2: finger-torque test, a fresh fail case]]
   - [[mechatronics/36-multi-fingered-grasping#Tutorials Q2 and Q3: total grasp force|Tutorials Q2 and Q3: total grasp force]]
9. **[[mechatronics/36-multi-fingered-grasping|Multi-fingered manipulation]]**
   - [[mechatronics/36-multi-fingered-grasping#Tutorials Q4 and Q5: grasp quality|Grasp quality]]
   - [[mechatronics/36-multi-fingered-grasping#Worked example 3: grasp quality from contact points (fresh)|Worked examples]] (2)
   - [[mechatronics/36-multi-fingered-grasping#Dexterity: finger placement and force distribution|Dexterity]]
   - [[mechatronics/36-multi-fingered-grasping#Limits: tutorial indices, stated plainly|Limits: tutorial indices, stated plainly]]
10. **[[mechatronics/37-compliant-motion-and-obstacle-avoidance|Obstacle avoidance]]**
   - [[mechatronics/37-compliant-motion-and-obstacle-avoidance#Step 2: potential fields|Potential fields]]
   - [[mechatronics/37-compliant-motion-and-obstacle-avoidance#Step 3: the potential at a point|Step 3: the potential at a point]]
   - [[mechatronics/37-compliant-motion-and-obstacle-avoidance#Worked example 2: repulsive potential, fresh numbers (and the cut-off)|Worked examples]] (2)
   - [[mechatronics/37-compliant-motion-and-obstacle-avoidance#The local-minimum trap|The local-minimum trap]]
   - [[mechatronics/37-compliant-motion-and-obstacle-avoidance#T_6 Q3: a robot inside the obstacle zone|T_6 Q3: a robot inside the obstacle zone]]
11. **[[mechatronics/37-compliant-motion-and-obstacle-avoidance|Robot constrained motion]]**
   - [[mechatronics/37-compliant-motion-and-obstacle-avoidance#Constrained motion: check the reach first|Check the reach first]]
   - [[mechatronics/37-compliant-motion-and-obstacle-avoidance#Constrained optimisation for joint and workspace limits|Constrained optimisation]]
   - [[mechatronics/37-compliant-motion-and-obstacle-avoidance#Worked example 4: limits choose between IK solutions (traced)|Worked example 4: limits choose between IK solutions (traced)]]
12. **[[mechatronics/37-compliant-motion-and-obstacle-avoidance|Robot compliant motion]]**
   - [[mechatronics/37-compliant-motion-and-obstacle-avoidance#Compliance: a robot that gives|Compliance]]
   - [[mechatronics/37-compliant-motion-and-obstacle-avoidance#Worked example 5: compliant force, soft vs stiff|Worked example 5: compliant force, soft vs stiff]]
   - [[mechatronics/37-compliant-motion-and-obstacle-avoidance#Limits: fields locally, compliance carefully|Limits: fields locally, compliance carefully]]

## Whole papers and mock exams

For timed practice, sit a whole paper closed-book, then mark it with the worked answers.

- [[old-unilag-systems-engineering/500l/ssg-515-mock-exam-1|Mock Exam 1]]
- [[old-unilag-systems-engineering/500l/ssg-515-mock-exam-2|Mock Exam 2]]
- [[old-unilag-systems-engineering/500l/ssg-515-mock-exam-3|Mock Exam 3]]

## About this page

The details come from the old UNILAG B.Sc. Systems Engineering curriculum. Where one line of the outline named several topics, each one is listed on its own. The topics are listed in the order you learn them, which is not always the order of the official outline. A topic whose lesson isn't written yet opens its Coming soon page. A topic marked *coming soon* gets its parts listed once its lesson is written. *(Asked in past papers)* is only shown where a question bank has a question on it.

Back to [[old-unilag-systems-engineering/index|all courses]].
