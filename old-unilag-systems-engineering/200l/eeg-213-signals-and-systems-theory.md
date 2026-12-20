---
id: 879b49b4-da28-431f-9569-ee7545456c37
kind: guide
---

# EEG 213: Signals and Systems Theory

**This page is the contents of EEG 213: the topics a course with this name usually covers, the lessons that teach them, and every part of each lesson you read.**

- **Level:** 200 Level, first semester
- **Units:** 2
- **Status:** Compulsory
- **Where to study it:** the [[signals-and-systems/index|Signals and Systems]] subject

## Topics

Read the topics in order. Under each topic is every part you read, in the order the lessons teach it, and each one links straight to it. Where a line says *worked examples*, start at the first one and work through them all.

1. **[[signals-and-systems/05-what-systems-are|System modelling]]**
   - [[control-theory/03-modelling-1#What a model is|What a model is]]
   - [[control-theory/03-modelling-1#The same equation in different clothes|The same equation in different clothes]]
   - [[control-theory/03-modelling-1#Why Laplace|Why Laplace]]
   - [[control-theory/03-modelling-1#The transforms worth knowing|The transforms worth knowing]]
   - [[control-theory/03-modelling-1#The transfer function of the car|The transfer function of the car]]
   - [[control-theory/03-modelling-1#What poles mean|What poles mean]]
   - [[control-theory/03-modelling-1#The five kinds of pole|The five kinds of pole]]
   - [[control-theory/03-modelling-1#Poles: the stability rule|Poles: the stability rule]]
   - [[control-theory/03-modelling-1#What zeros mean|What zeros mean]]
   - [[control-theory/03-modelling-1#Right-half-plane zeros in real life|Right-half-plane zeros in real life]]
   - [[control-theory/03-modelling-1#Worked example 1: a tank, from balance to poles|Worked examples]] (4): start at the first and work through all 4
2. **[[signals-and-systems/01-what-signals-are|Analog signals]]**
   - [[digital-signal-processing/01-signals-and-systems#What a signal is, precisely|What a signal is, precisely]]
   - [[digital-signal-processing/01-signals-and-systems#The building-block signals|The building-block signals]]
   - [[digital-signal-processing/01-signals-and-systems#What a system does|What a system does]]
   - [[digital-signal-processing/01-signals-and-systems#LTI — the abstraction that makes DSP tractable|LTI — the abstraction that makes DSP tractable]]
   - [[digital-signal-processing/01-signals-and-systems#Why DSP is everywhere|Why DSP is everywhere]]
   - [[digital-signal-processing/01-signals-and-systems#Key insight|Key insight]]
3. **[[signals-and-systems/09-convolution-1-the-idea|Convolution and correlation]]**
   - [[digital-signal-processing/05-convolution-and-lti-systems#The impulse response|The impulse response]]
   - [[digital-signal-processing/05-convolution-and-lti-systems#Convolution, mechanically|Convolution, mechanically]]
   - [[digital-signal-processing/05-convolution-and-lti-systems#The convolution theorem — the payoff|The convolution theorem — the payoff]]
   - [[digital-signal-processing/05-convolution-and-lti-systems#The frequency response|The frequency response]]
   - [[digital-signal-processing/05-convolution-and-lti-systems#Convolution beyond audio|Convolution beyond audio]]
   - [[digital-signal-processing/05-convolution-and-lti-systems#Key insight|Key insight]]
4. **[[signals-and-systems/12-fourier-series|The Fourier transform]]**
   - [[digital-signal-processing/03-the-frequency-domain#The big idea|The big idea]]
   - [[digital-signal-processing/03-the-frequency-domain#Why the frequency view is so powerful|Why the frequency view is so powerful]]
   - [[digital-signal-processing/03-the-frequency-domain#The Fourier family|The Fourier family]]
   - [[digital-signal-processing/03-the-frequency-domain#Reading a DFT output|Reading a DFT output]]
   - [[digital-signal-processing/03-the-frequency-domain#Why complex numbers?|Why complex numbers?]]
   - [[digital-signal-processing/03-the-frequency-domain#Key insight|Key insight]]
5. **[[mathematics/06-calculus/10-fourier-and-transforms/04-the-laplace-transform|The Laplace transform]]**
6. **[[mathematics/05-probability-statistics/06-stochastic-processes/02-continuous-time-stochastic-processes|Random processes]]**
7. **[[signals-and-systems/20-sampling|Sampled signals and systems]]**
   - [[digital-signal-processing/02-sampling-and-aliasing#Sampling|Sampling]]
   - [[digital-signal-processing/02-sampling-and-aliasing#The Nyquist–Shannon sampling theorem|The Nyquist–Shannon sampling theorem]]
   - [[digital-signal-processing/02-sampling-and-aliasing#Aliasing — what goes wrong|Aliasing — what goes wrong]]
   - [[digital-signal-processing/02-sampling-and-aliasing#The anti-aliasing filter — mandatory, and it comes first|The anti-aliasing filter — mandatory, and it comes first]]
   - [[digital-signal-processing/02-sampling-and-aliasing#Why the standard rates are what they are|Why the standard rates are what they are]]
   - [[digital-signal-processing/02-sampling-and-aliasing#Quantisation — the other approximation|Quantisation — the other approximation]]
   - [[digital-signal-processing/02-sampling-and-aliasing#Key insight|Key insight]]
8. **[[signals-and-systems/22-the-z-transform|Discrete transforms and the z-transform]]**
   - [[control-theory/48-digital-control-1#What digital control is|What digital control is]]
   - [[control-theory/48-digital-control-1#Effect 1: the hold adds delay|Effect 1: the hold adds delay]]
   - [[control-theory/48-digital-control-1#Effect 2: aliasing|Effect 2: aliasing]]
   - [[control-theory/48-digital-control-1#Effect 3: quantisation|Effect 3: quantisation]]
   - [[control-theory/48-digital-control-1#Choosing the sample rate|Choosing the sample rate]]
   - [[control-theory/48-digital-control-1#Too slow, too fast, and jitter|Too slow, too fast, and jitter]]
   - [[control-theory/48-digital-control-1#The z-transform|The z-transform]]
   - [[control-theory/48-digital-control-1#Discrete stability|Discrete stability]]
   - [[control-theory/48-digital-control-1#The discrete stability test|The discrete stability test]]
   - [[control-theory/48-digital-control-1#Worked example 1: where do the poles land?|Worked examples]] (8): start at the first and work through all 8
   - [[control-theory/48-digital-control-1#Runnable check: pole maps and one alias|Runnable check: pole maps and one alias]]
9. **[[signals-and-systems/23-analog-filters|Analog and digital filters]]**
   - [[digital-signal-processing/07-digital-filters#What a filter is|What a filter is]]
   - [[digital-signal-processing/07-digital-filters#FIR — Finite Impulse Response|FIR — Finite Impulse Response]]
   - [[digital-signal-processing/07-digital-filters#IIR — Infinite Impulse Response|IIR — Infinite Impulse Response]]
   - [[digital-signal-processing/07-digital-filters#The choice|The choice]]
   - [[digital-signal-processing/07-digital-filters#Poles, zeros and the z-transform|Poles, zeros and the z-transform]]
   - [[digital-signal-processing/07-digital-filters#Practical warnings|Practical warnings]]
   - [[digital-signal-processing/07-digital-filters#Key insight|Key insight]]
   - [[digital-signal-processing/07-digital-filters#Designing an IIR filter from an analog one|Designing an IIR filter from an analog one]]
10. **[[control-theory/01-what-control-theory-is-1|Control strategies: open loop, feedforward and feedback]]**
   - [[control-theory/01-what-control-theory-is-1#What control theory is|What control theory is]]
   - [[control-theory/01-what-control-theory-is-1#Open loop: decide, apply, hope|Open loop: decide, apply, hope]]
   - [[control-theory/01-what-control-theory-is-1#Closed loop: measure, compare, correct|Closed loop: measure, compare, correct]]
   - [[control-theory/01-what-control-theory-is-1#The cruise control on a hill: the setup|The cruise control on a hill: the setup]]
   - [[control-theory/01-what-control-theory-is-1#The cruise control on a hill: what happens|The cruise control on a hill: what happens]]
   - [[control-theory/01-what-control-theory-is-1#What feedback buys you: disturbances and a wrong model|What feedback buys you: disturbances and a wrong model]]
   - [[control-theory/01-what-control-theory-is-1#What feedback buys you: unstable plants and faster ones|What feedback buys you: unstable plants and faster ones]]
   - [[control-theory/01-what-control-theory-is-1#Worked example 1: a boat, open loop against closed loop on a current|Worked examples]] (6): start at the first and work through all 6
11. **[[signals-and-systems/19-stability-from-poles|Stability analysis]]**
   - [[control-theory/16-stability-1#What stability means|What stability means]]
   - [[control-theory/16-stability-1#The three cases|The three cases]]
   - [[control-theory/16-stability-1#Routh–Hurwitz: the free check first|Routh–Hurwitz: the free check first]]
   - [[control-theory/16-stability-1#Worked example 1: the free check, and where it stops|Worked examples]] (2): start at the first and work through all 2
   - [[control-theory/16-stability-1#The Routh array|The Routh array]]
   - [[control-theory/16-stability-1#Worked example 2: counting right-half-plane roots on a cubic|Worked examples]] (2): start at the first and work through all 2
   - [[control-theory/16-stability-1#Routh with the gain left in|Routh with the gain left in]]
   - [[control-theory/16-stability-1#The stable range and the ultimate gain|The stable range and the ultimate gain]]
   - [[control-theory/16-stability-1#Worked example 3: a stable gain range, with fresh numbers|Worked examples]] (2): start at the first and work through all 2
   - [[control-theory/16-stability-1#Stability isn't yes or no|Stability isn't yes or no]]
   - [[control-theory/16-stability-1#Runnable check: the first column as K grows|Runnable check: the first column as K grows]]
   - [[control-theory/16-stability-1#Worked example 4: reading a first column's signs (the counting slip)|Worked examples]] (2): start at the first and work through all 2
12. **[[control-theory/14-time-response-1|Performance analysis]]**
   - [[control-theory/14-time-response-1#What time response is|What time response is]]
   - [[control-theory/14-time-response-1#First-order systems|First-order systems]]
   - [[control-theory/14-time-response-1#The car's first-order response|The car's first-order response]]
   - [[control-theory/14-time-response-1#Worked example 1: a first-order step, with fresh numbers|Worked examples]] (2): start at the first and work through all 2
   - [[control-theory/14-time-response-1#Forced and natural response|Forced and natural response]]
   - [[control-theory/14-time-response-1#Worked example 2: forced and natural parts, split by hand|Worked examples]] (2): start at the first and work through all 2
   - [[control-theory/14-time-response-1#Reading a first-order step response|Reading a first-order step response]]
   - [[control-theory/14-time-response-1#Worked example 3: reading a model off a first-order plot|Worked examples]] (2): start at the first and work through all 2
   - [[control-theory/14-time-response-1#Second-order systems: the two numbers|Second-order systems: the two numbers]]
   - [[control-theory/14-time-response-1#Second-order systems: the four shapes|Second-order systems: the four shapes]]
   - [[control-theory/14-time-response-1#Reading the poles|Reading the poles]]
   - [[control-theory/14-time-response-1#What each distance means|What each distance means]]
   - [[control-theory/14-time-response-1#Step response specifications|Step response specifications]]
   - [[control-theory/14-time-response-1#The suspension, worked|The suspension, worked]]
   - [[control-theory/14-time-response-1#Two results that shape design|Two results that shape design]]
   - [[control-theory/14-time-response-1#Worked example 4: second-order specifications, worked|Worked examples]] (4): start at the first and work through all 4
13. **[[control-theory/20-sensitivity-to-parameter-changes|Sensitivity analysis]]**
   - [[control-theory/20-sensitivity-to-parameter-changes#What sensitivity to parameter changes is|What sensitivity to parameter changes is]]
   - [[control-theory/20-sensitivity-to-parameter-changes#The two functions, derived|The two functions, derived]]
   - [[control-theory/20-sensitivity-to-parameter-changes#Worked example 1: S and T at several frequencies|Worked examples]] (10): start at the first and work through all 10
   - [[control-theory/20-sensitivity-to-parameter-changes#Runnable check: S and T from the formula|Runnable check: S and T from the formula]]
14. **[[control-theory/26-frequency-response-1|Frequency-domain design, lag and lead compensation]]**
   - [[control-theory/26-frequency-response-1#What frequency response is|What frequency response is]]
   - [[control-theory/26-frequency-response-1#Why engineers love it|Why engineers love it]]
   - [[control-theory/26-frequency-response-1#Bode plots and decibels|Bode plots and decibels]]
   - [[control-theory/26-frequency-response-1#The building blocks|The building blocks]]
   - [[control-theory/26-frequency-response-1#One pole in detail|One pole in detail]]
   - [[control-theory/26-frequency-response-1#Sketching by hand|Sketching by hand]]
   - [[control-theory/26-frequency-response-1#Sketching our loop|Sketching our loop]]
   - [[control-theory/26-frequency-response-1#Our loop's Bode plot|Our loop's Bode plot]]
   - [[control-theory/26-frequency-response-1#Second-order resonance|Second-order resonance]]
   - [[control-theory/26-frequency-response-1#Why resonance is dangerous|Why resonance is dangerous]]
   - [[control-theory/26-frequency-response-1#Worked example 1: gain and phase at chosen frequencies|Worked examples]] (8): start at the first and work through all 8
   - [[control-theory/26-frequency-response-1#Runnable check: evaluate a Bode point anywhere|Runnable check: evaluate a Bode point anywhere]]
15. **[[control-theory/21-pid-control-1|PID controllers]]**
   - [[control-theory/21-pid-control-1#What PID control is|What PID control is]]
   - [[control-theory/21-pid-control-1#Worked example 1: the three terms at one instant|Worked examples]] (2): start at the first and work through all 2
   - [[control-theory/21-pid-control-1#Proportional|Proportional]]
   - [[control-theory/21-pid-control-1#Worked example 2: proportional offset: smaller, never zero|Worked examples]] (2): start at the first and work through all 2
   - [[control-theory/21-pid-control-1#Integral|Integral]]
   - [[control-theory/21-pid-control-1#Integral windup: the classic bug|Integral windup: the classic bug]]
   - [[control-theory/21-pid-control-1#Worked example 3: windup counted in units, before it is seen|Worked examples]] (2): start at the first and work through all 2
   - [[control-theory/21-pid-control-1#Windup in the car|Windup in the car]]
   - [[control-theory/21-pid-control-1#Three fixes for windup|Three fixes for windup]]
   - [[control-theory/21-pid-control-1#Derivative|Derivative]]
   - [[control-theory/21-pid-control-1#Worked example 4: what a filtered derivative does to signal and noise|Worked examples]] (2): start at the first and work through all 2
   - [[control-theory/21-pid-control-1#Derivative: kick and dead time|Derivative: kick and dead time]]
   - [[control-theory/21-pid-control-1#Worked example 5: derivative kick, counted|Worked examples]] (2): start at the first and work through all 2
16. **[[control-theory/50-nonlinear-systems|Elements of non-linear control]]**
   - [[control-theory/50-nonlinear-systems#What a nonlinear system is|What a nonlinear system is]]
   - [[control-theory/50-nonlinear-systems#Hard nonlinearities|Hard nonlinearities]]
   - [[control-theory/50-nonlinear-systems#Equilibrium points|Equilibrium points]]
   - [[control-theory/50-nonlinear-systems#Behaviours with no linear equivalent|Behaviours with no linear equivalent]]
   - [[control-theory/50-nonlinear-systems#Stability becomes local|Stability becomes local]]
   - [[control-theory/50-nonlinear-systems#Worked example 1: three equilibria, classified|Worked examples]] (6): start at the first and work through all 6
   - [[control-theory/50-nonlinear-systems#Runnable check: classify the three equilibria|Runnable check: classify the three equilibria]]

## About this page

The details come from the old UNILAG B.Sc. Systems Engineering curriculum. Where one line of the outline named several topics, each one is listed on its own. The programme document gives this course no outline, so its topics are the usual ones for a course of this name. A topic whose lesson isn't written yet opens its Coming soon page. A topic marked *coming soon* gets its parts listed once its lesson is written.

Back to [[old-unilag-systems-engineering/index|all courses]].
