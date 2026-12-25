---
id: 2f6f4430-310c-44a6-b18d-6ff92927f770
kind: guide
---

# EEG 317: Instrumentation and Measurement

**This page is the contents of EEG 317: the topics a course with this name usually covers, the lessons that teach them, and every part of each lesson you read.**

- **Level:** 300 Level, first semester
- **Units:** 2
- **Status:** Compulsory
- **Where to study it:** the [[mechatronics/index|Mechatronics]] subject

## Topics

Read the topics in order. Under each topic is every part you read, in the order the lessons teach it, and each one links straight to it. Where a line says *worked examples*, start at the first one and work through them all.

1. **[[mechatronics/05-sensors-and-transducers|Why measurement matters; the measurement system block diagram]]**
   - [[mechatronics/05-sensors-and-transducers#What a sensor is|What a sensor is]]
   - [[mechatronics/05-sensors-and-transducers#A spring is a transducer|A spring is a transducer]]
   - [[mechatronics/05-sensors-and-transducers#Worked example 1: force from a stretch, the plain case|Worked examples]] (4)
   - [[mechatronics/05-sensors-and-transducers#Sensor or transducer?|Sensor or transducer?]]
   - [[mechatronics/05-sensors-and-transducers#The mechatronic measurement loop|The mechatronic measurement loop]]
   - [[mechatronics/05-sensors-and-transducers#The instrumentation chain|The instrumentation chain]]
   - [[mechatronics/05-sensors-and-transducers#Families of sensors|Families of sensors]]
2. **[[mechatronics/06-sensor-performance-characteristics|Static and dynamic characteristics of instruments]]**
   - [[mechatronics/06-sensor-performance-characteristics#What the characteristics are for|What the characteristics are for]]
   - [[mechatronics/06-sensor-performance-characteristics#Sensitivity|Sensitivity]]
   - [[mechatronics/06-sensor-performance-characteristics#Sensitivity and linearity on one graph|Sensitivity and linearity on one graph]]
   - [[mechatronics/06-sensor-performance-characteristics#Worked example 1: sensitivity, the plain case|Worked examples]] (4)
   - [[mechatronics/06-sensor-performance-characteristics#Resolution|Resolution]]
   - [[mechatronics/06-sensor-performance-characteristics#Accuracy|Accuracy]]
   - [[mechatronics/06-sensor-performance-characteristics#Worked example 5: error as a percentage, with its sign|Worked example 5: error as a percentage, with its sign]]
   - [[mechatronics/06-sensor-performance-characteristics#Precision|Precision]]
   - [[mechatronics/06-sensor-performance-characteristics#Accuracy and precision side by side|Accuracy and precision side by side]]
   - [[mechatronics/06-sensor-performance-characteristics#Repeatability, backlash and range|Repeatability, backlash and range]]
3. **[[mechatronics/08-measurement-uncertainty|Types of error: gross, systematic, random and dynamic]]**
   - [[mechatronics/08-measurement-uncertainty#What error propagation is|What error propagation is]]
   - [[mechatronics/08-measurement-uncertainty#The rule, in words and in symbols|The rule, in words and in symbols]]
   - [[mechatronics/08-measurement-uncertainty#The power rule shortcut|The power rule shortcut]]
   - [[mechatronics/08-measurement-uncertainty#Worked example 1: the robot's speed — the values|Worked examples]] (5)
   - [[mechatronics/08-measurement-uncertainty#When the formula is not a product of powers|When the formula is not a product of powers]]
   - [[mechatronics/08-measurement-uncertainty#The impedance by partial derivatives|The impedance by partial derivatives]]
   - [[mechatronics/08-measurement-uncertainty#Worked example 3: electrical power, where a square wins|Worked examples]] (3)
4. **[[electrical-measurement-and-instrumentation/02-the-pmmc-meter|Meters: PMMC, DC voltmeters and ammeters, range extension and RMS voltmeters]]**
5. **[[electrical-measurement-and-instrumentation/06-electronic-voltmeters-and-digital-multimeters|Electronic voltmeters and digital multimeters]]**
6. **[[electrical-measurement-and-instrumentation/07-potentiometers|Potentiometers and the Q-meter]]**
7. **[[electrical-measurement-and-instrumentation/09-dc-bridges|DC and AC bridges: Wheatstone, Kelvin, Maxwell, Schering and Wien]]**
8. **[[digital-signal-processing/06-spectral-analysis|Signal, wave, harmonic distortion and spectrum analysers]]**
   - [[digital-signal-processing/06-spectral-analysis#What spectral analysis is|What spectral analysis is]]
   - [[digital-signal-processing/06-spectral-analysis#Leakage — the first problem|Leakage — the first problem]]
   - [[digital-signal-processing/06-spectral-analysis#Windowing — the fix|Windowing — the fix]]
   - [[digital-signal-processing/06-spectral-analysis#The resolution/latency trade — the second problem|The resolution/latency trade — the second problem]]
   - [[digital-signal-processing/06-spectral-analysis#The spectrogram — seeing frequency change over time|The spectrogram — seeing frequency change over time]]
   - [[digital-signal-processing/06-spectral-analysis#Practical spectral analysis|Practical spectral analysis]]
   - [[digital-signal-processing/06-spectral-analysis#Key insight|Key insight]]
9. **[[electrical-measurement-and-instrumentation/11-the-oscilloscope|Oscilloscopes: CRT, dual beam, dual trace, digital storage, Lissajous patterns]]**
10. **[[mechatronics/07-choosing-and-classifying-sensors|Transducers and their classification]]**
   - [[mechatronics/07-choosing-and-classifying-sensors#What classifying and choosing mean|What classifying and choosing mean]]
   - [[mechatronics/07-choosing-and-classifying-sensors#1. By signal character: analogue or digital|1. By signal character: analogue or digital]]
   - [[mechatronics/07-choosing-and-classifying-sensors#2. By power supply: active or passive|2. By power supply: active or passive]]
   - [[mechatronics/07-choosing-and-classifying-sensors#3. By mode of operation: deflection or null|3. By mode of operation: deflection or null]]
   - [[mechatronics/07-choosing-and-classifying-sensors#4. By subject of measurement|4. By subject of measurement]]
   - [[mechatronics/07-choosing-and-classifying-sensors#How each classification affects performance|How each classification affects performance]]
   - [[mechatronics/07-choosing-and-classifying-sensors#The six selection criteria|The six selection criteria]]
   - [[mechatronics/07-choosing-and-classifying-sensors#The role of the datasheet|The role of the datasheet]]
   - [[mechatronics/07-choosing-and-classifying-sensors#Worked example 1: the range coverage check|Worked examples]] (4)
11. **[[continuum-mechanics/09-strain-measures|Resistive transducers: potentiometers and strain gauges]]**
   - [[continuum-mechanics/09-strain-measures#What strain is|What strain is]]
   - [[continuum-mechanics/09-strain-measures#The requirement|The requirement]]
   - [[continuum-mechanics/09-strain-measures#The Cauchy–Green tensors|The Cauchy–Green tensors]]
   - [[continuum-mechanics/09-strain-measures#Green–Lagrange strain|Green–Lagrange strain]]
   - [[continuum-mechanics/09-strain-measures#What Green–Lagrange strain is good for|What Green–Lagrange strain is good for]]
   - [[continuum-mechanics/09-strain-measures#Infinitesimal strain|Infinitesimal strain]]
   - [[continuum-mechanics/09-strain-measures#The engineering shear strain trap|The engineering shear strain trap]]
   - [[continuum-mechanics/09-strain-measures#Where infinitesimal strain breaks|Where infinitesimal strain breaks]]
   - [[continuum-mechanics/09-strain-measures#Worked example: strain from a displacement field|Worked example: strain from a displacement field]]
   - [[continuum-mechanics/09-strain-measures#The other measures|The other measures]]
   - [[continuum-mechanics/09-strain-measures#Why plasticity uses true strain|Why plasticity uses true strain]]
   - [[continuum-mechanics/09-strain-measures#Reading a strain state|Reading a strain state]]
   - [[continuum-mechanics/09-strain-measures#Measuring it|Measuring it]]
   - [[continuum-mechanics/09-strain-measures#Stress is worked out from strain|Stress is worked out from strain]]
12. **[[electrical-measurement-and-instrumentation/15-capacitive-and-inductive-transducers-and-the-lvdt|Capacitive and inductive transducers; the LVDT]]**
13. **[[mechatronics/09-measuring-temperature|Temperature transducers: thermocouples, thermistors and RTDs]]**
   - [[mechatronics/09-measuring-temperature#What measuring temperature is|What measuring temperature is]]
   - [[mechatronics/09-measuring-temperature#Three families, three translations|Three families, three translations]]
   - [[mechatronics/09-measuring-temperature#Why temperature is measured by proxy|Why temperature is measured by proxy]]
   - [[mechatronics/09-measuring-temperature#The three families side by side|The three families side by side]]
   - [[mechatronics/09-measuring-temperature#Thermocouples: a voltage from a difference|Thermocouples: a voltage from a difference]]
   - [[mechatronics/09-measuring-temperature#Worked example 1: thermocouple voltage from a difference|Worked examples]] (2)
   - [[mechatronics/09-measuring-temperature#Resistance thermometers: resistance that rises steadily|Resistance thermometers: resistance that rises steadily]]
   - [[mechatronics/09-measuring-temperature#Worked example 3: Pt100 resistance at a temperature|Worked examples]] (2)
   - [[mechatronics/09-measuring-temperature#Thermistors: resistance that falls, then a divider|Thermistors: resistance that falls, then a divider]]
   - [[mechatronics/09-measuring-temperature#Worked example 5: divider voltage at 50 degrees|Worked examples]] (2)
   - [[mechatronics/09-measuring-temperature#Runnable check|Runnable check]]
14. **[[mechatronics/10-measuring-vibration-and-acceleration|Piezoelectric transducers]]**
   - [[mechatronics/10-measuring-vibration-and-acceleration#What measuring vibration is|What measuring vibration is]]
   - [[mechatronics/10-measuring-vibration-and-acceleration#Two kinds of accelerometer|Two kinds of accelerometer]]
   - [[mechatronics/10-measuring-vibration-and-acceleration#How a piezoelectric accelerometer works|How a piezoelectric accelerometer works]]
   - [[mechatronics/10-measuring-vibration-and-acceleration#Mounting is part of the measurement|Mounting is part of the measurement]]
   - [[mechatronics/10-measuring-vibration-and-acceleration#Worked example 1: charge from acceleration|Worked examples]] (3)
   - [[mechatronics/10-measuring-vibration-and-acceleration#Resonance: the trap that sizes lie about|Resonance: the trap that sizes lie about]]
   - [[mechatronics/10-measuring-vibration-and-acceleration#Worked example 4: is 1 kHz safely below a 20 kHz resonance?|Worked examples]] (2)
   - [[mechatronics/10-measuring-vibration-and-acceleration#Runnable check|Runnable check]]
15. **[[electrical-measurement-and-instrumentation/16-light-transducers|Light transducers: photovoltaic cells and LDRs]]**

## About this page

The details come from the old UNILAG B.Sc. Systems Engineering curriculum. Where one line of the outline named several topics, each one is listed on its own. The programme document gives this course no outline, so its topics are the usual ones for a course of this name. A topic whose lesson isn't written yet opens its Coming soon page. A topic marked *coming soon* gets its parts listed once its lesson is written.

Back to [[old-unilag-systems-engineering/index|all courses]].
