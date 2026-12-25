---
id: dc6ea25c-c2ff-4bd8-887c-d978da48bfb5
---


# Biomedical and Health Tech Engineer

**A biomedical engineer applies engineering to medicine and the human body: designing medical devices, imaging machines, artificial limbs and the equipment hospitals run on. A health tech engineer builds the software and data systems of healthcare: patient records, telemedicine, health apps, and AI that reads scans.**

## Before you start
<!-- bite: 0d4474a0-eafc-48c6-a4f7-2e5b52ce497d -->

You've read [[tech-careers/13-fintech-engineer|Fintech Engineer]] and [[tech-careers/17-embedded-and-mechatronics-engineer|Embedded and Mechatronics Engineer]].

After this lesson you will be able to:

- name the areas of biomedical and health tech, and what each builds;
- describe a medical device engineer's normal day;
- say what the numbers show about these jobs;
- explain why regulation and safety shape the whole job;
- list the route through the vault, and what's not in it yet.

## What a biomedical and health tech engineer is
<!-- bite: 564a3d30-77de-4219-adcf-1f901af2c5d4 -->

Heart monitors, X-ray machines, hospital records and telemedicine apps are all engineering. What does it take to build technology where a bug can hurt a patient?

This work is like fintech ([[tech-careers/13-fintech-engineer|lesson 13]]): ordinary engineering skills applied to one industry, where mistakes are costly and regulators check your work. In fintech a bug loses money; here it can harm a patient.

## The areas of health tech
<!-- bite: 9e44066d-6774-44cc-b0c8-04dd1b4d8780 -->

![The areas of biomedical and health tech: medical devices (embedded systems and signals), medical imaging (image processing and ML), health software and data (software and privacy), and hospital equipment (clinical engineering)](images/tc-health-areas.svg)

1. **Medical devices**: heart monitors, infusion pumps, glucose meters. Embedded systems ([[tech-careers/17-embedded-and-mechatronics-engineer|lesson 17]]) plus signal processing.
2. **Medical imaging**: X-ray, ultrasound, CT and MRI machines, and the AI that helps read their images.
3. **Health software and data**: hospital records, lab systems, telemedicine and health apps, with strict privacy.
4. **Clinical engineering**: installing, maintaining and repairing hospital equipment so it's safe to use.

## Think of it like this
<!-- bite: d9e786f9-e2ad-459b-8f87-201973a01ebb -->

Think of a pharmacy. Anyone can sell biscuits, but medicines are checked: who made them, whether they're safe, whether the dose is right, and a pharmacist signs for them. Selling the wrong medicine harms people, so the whole trade runs on checks and records.

Health tech is engineering under the same rules. The code and the circuits matter, but so does proving, on paper, that they're safe.

Where the picture stops working: a medicine is the same every time. A device or app changes with every update, and each change has to be checked again.

## Terms used in this lesson
<!-- bite: 36a8b94a-35c6-4115-af72-e3d97a2161cb -->

1. **Medical device**: A medical device is any instrument, machine or software used to diagnose, prevent or treat illness.
2. **ECG**: An ECG (electrocardiogram) records the heart's electrical signals, shown as the familiar wavy line.
3. **Regulator**: A regulator is the government body that approves medical devices before they can be sold; in Nigeria, NAFDAC.
4. **Clinical engineering**: Clinical engineering is managing and maintaining medical equipment in hospitals.
5. **Health data**: Health data is information about a person's health, treated as extra-sensitive by privacy laws.

## 1. A normal day
<!-- bite: b42540a8-55e1-4e0a-8eee-2f5512e905ce -->

![One normal day for a medical device software engineer: stand-up, writing firmware for a heart monitor, filtering a noisy ECG signal, writing up a risk analysis, a review with a clinician](images/tc-health-day.svg)

1. **9:00, stand-up.**
2. **9:30, write firmware** for a portable heart monitor.
3. **13:00, filter a noisy ECG**: the patient's movement adds noise. Clean it without hiding a real problem.
4. **14:30, risk analysis**: what happens if the battery dies mid-reading? Write down every way it could fail, and how the design prevents harm.
5. **16:00, review with a clinician**: does the alarm go off at the right moments, and is it clear to a busy nurse?

## 1. A normal day: what it tells you
<!-- bite: 70f1a4d1-70fc-4db0-900c-7ab5b036deb5 -->

Half the job is engineering; the other half is **proving it's safe**: risk analysis, documentation and testing that a regulator can check. Engineers who like careful, well-documented work do well here.

## 2. Where it's heading: steady growth
<!-- bite: 07d9c641-9cf3-466b-a83a-a8ac5c3d7e12 -->

![US Bureau of Labor Statistics projections for 2025 to 2035: health information technologists 16%, bioengineers and biomedical engineers 8%, all jobs 3%](images/tc-bls-health.svg)

The US Bureau of Labor Statistics projects from 2025 to 2035:

- **bioengineers and biomedical engineers**: **8%** growth, a small job (about **23,800** in the US) with a median pay of **$109,370**;
- **health information technologists and medical registrars**, who manage health data: **16%**.

## 2. Where it's heading: why
<!-- bite: 22ac4b28-8d22-44df-9e6e-93fff9e2dd44 -->

1. **Ageing populations** in many countries need more care, devices and monitoring.
2. **Health data and AI**: hospitals are moving to digital records, and AI is starting to help read scans and flag risks. Each of those needs engineers who understand both the technology and the medical rules.
3. **Care outside hospitals**: telemedicine and wearable monitors bring care to people far from a hospital.

AI doesn't remove the human here: regulators require people to take responsibility for safety, and doctors need to trust the tools.

## 3. What you need to know
<!-- bite: 2bb4e0f9-3c3f-4796-9143-5c83c1007539 -->

![The route to biomedical and health tech: programming, maths and statistics, embedded systems and signal processing, image processing and computer vision, data privacy and security, risk and reliability, then biology, physiology and device rules (not in the vault yet)](images/tc-health-route.svg)

Learn them in the order the picture shows; the next part lists each one with its lesson.

## 3. What you need to know, in order
<!-- bite: b9872f92-a234-442a-958e-f99983cc8046 -->

1. [[programming-fundamentals/index|Programming Fundamentals]], [[mathematics/05-probability-statistics/index|probability and statistics]].
2. **Devices**: [[hardware/03-embedded-systems|embedded systems]], [[hardware/04-microcontrollers|microcontrollers]], and [[digital-signal-processing/index|Digital Signal Processing]] ([[digital-signal-processing/07-digital-filters|digital filters]] for signals like ECGs).
3. **Imaging**: [[image-processing/index|Image Processing]] and [[machine-learning/09-computer-vision/index|computer vision]].
4. **Health software and data**: [[backend/index|Backend]], [[databases/index|Databases]], and [[cybersecurity/index|security]]: health records are a top target for attackers.
5. **Safety**: [[engineering-design-and-prototyping/30-failure-mode-and-effects-analysis|failure mode and effects analysis]], [[reliability-engineering/index|Reliability Engineering]] and [[engineering-design-and-prototyping/32-safety-and-risk|safety and risk]].
6. Human biology and physiology, and medical device regulation. **Not in the vault yet.**

## 4. How people get in
<!-- bite: d5d52f45-b409-411c-b208-17e61a721d0a -->

**Two doors**, like space:

1. **Biomedical, electrical or mechanical engineering degree** for devices, imaging and clinical engineering. Some Nigerian universities offer biomedical engineering degrees.
2. **Software and data** for health software, records and AI. A software engineer ([[tech-careers/02-software-engineer|lesson 02]]), data scientist ([[tech-careers/06-data-scientist|lesson 06]]) or ML engineer ([[tech-careers/08-machine-learning-engineer|lesson 08]]) can join health tech companies and learn the medical side on the job.

**The proof:**

1. **Device side**: a heart-rate or temperature monitor on a microcontroller, with signal filtering and an alarm, plus a written risk analysis (an FMEA table) of how it could fail.
2. **Data side**: an analysis or model on a public, anonymised health dataset, with a clear note on its limits and who it could harm if wrong.
3. **Software side**: a small appointment or records app that handles privacy properly: access control, audit logs, encrypted data.

## 5. The Nigerian angle
<!-- bite: a5adc7ba-944b-42e8-8e34-44a04d25a8a6 -->

**Real local needs.** Hospitals need engineers to install, maintain and repair equipment, and broken equipment that nobody can fix is a common problem. Clinical engineering is steady, useful work here.

**Health tech start-ups** build telemedicine, pharmacy delivery, hospital software and health insurance tools, often for people far from a good hospital.

**Rules to know**: **NAFDAC** regulates medical devices in Nigeria, and the **Nigeria Data Protection Act 2023** treats health data as sensitive. Knowing them makes you more useful than someone who only knows the code.

**Abroad**: medical device and imaging companies are mostly in the US, Europe and Asia; many Nigerian biomedical engineers do a master's abroad.

We haven't found a reliable source for Nigerian biomedical or health tech salaries, so this lesson doesn't quote one.

## Common pitfalls
<!-- bite: 89c65519-7e06-4296-8e90-6d3180ce6f2a -->

1. **Skipping the paperwork.** In health tech, documentation and risk analysis are the job, not extra work.
2. **Ignoring the users.** Nurses and doctors are busy and tired. A device that confuses them is dangerous.
3. **Careless with data.** Health records are among the most sensitive data there is. Learn privacy and security first.
4. **AI without humility.** A model that reads scans well on one hospital's data can fail on another's. Test widely and state the limits.

## Check your understanding
<!-- bite: 1e00d891-48a5-484e-89b3-37d8aa968f8a -->

1. <!-- q: mcq id="790da7fd" -->
   Which area of health tech is an engineer working in when she repairs a hospital's broken ultrasound machine?

   - [ ] health software and data
   - [ ] medical imaging AI
   - [x] clinical engineering
   - [ ] telemedicine

   <details><summary>Answer</summary>

   Clinical engineering: installing, maintaining and repairing hospital equipment.

   </details>

2. <!-- q: exact id="d240f502" answer="16" accept="16%" -->
   The US Bureau of Labor Statistics projects growth from 2025 to 2035: health information technologists and medical registrars 16%, bioengineers and biomedical engineers 8%, all jobs 3%. What's the figure for health information technologists? (Type the number.)

   <details><summary>Answer</summary>

   16%, twice the figure for biomedical engineers.

   </details>

## Check your understanding: more questions
<!-- bite: 6e752011-bfd5-4b9b-90e1-85d91a74eb9e -->

1. <!-- q: open id="00d215c0" -->
   A portable heart monitor's battery could die mid-reading. What does a risk analysis do with that, and why does it matter here more than in most software?

   <details><summary>Answer</summary>

   It writes down the failure, how likely and how harmful it is, and how the design prevents harm (a low-battery warning, saving the reading). It matters more because a failure can hurt a patient, and regulators check the analysis before approving the device.

   </details>

2. <!-- q: open id="feb24ecb" -->
   Why does this lesson compare health tech with fintech?

   <details><summary>Answer</summary>

   Both apply ordinary engineering skills to one industry where mistakes are costly and regulators check the work: money in fintech, patients' health here.

   </details>

3. <!-- q: open id="7f77c691" -->
   An AI model reads chest X-rays well on one hospital's images. Why test it on other hospitals' images before trusting it?

   <details><summary>Answer</summary>

   Different machines, settings and patients can change the images, and a model can fail quietly on data unlike what it trained on. Testing widely shows where it works and where it doesn't.

   </details>

## Before moving on
<!-- bite: 429e2dfd-329e-479d-9760-ac1247a7bf08 -->

You can name the areas of health tech, describe a device engineer's day, read the BLS numbers, explain why safety and regulation shape the job, and list the route through the vault and its gaps.

**Next:** [[tech-careers/14-forward-deployed-engineer|Forward Deployed Engineer]]: the engineer sent into a customer's company to make AI work there.

## About this lesson
<!-- bite: 6e0a2714-a7f9-40d4-9004-06e72f42787e -->

- **Level:** beginner. Part of [[tech-careers/index|Tech Careers]], read after [[tech-careers/13-fintech-engineer|lesson 13]].
- **Sources:** US Bureau of Labor Statistics, *Occupational Outlook Handbook*, 2025–35 edition: [Bioengineers and Biomedical Engineers](https://www.bls.gov/ooh/architecture-and-engineering/biomedical-engineers.htm) (8%; 23,800 jobs; median $109,370 in May 2025), [Health Information Technologists and Medical Registrars](https://www.bls.gov/ooh/healthcare/health-information-technologists-and-medical-registrars.htm) (16%; 42,000 jobs). Checked 2026-12-09.
- **Not checked:** Nigerian salary figures; none quoted. NAFDAC's medical device rules and the Data Protection Act are named, not summarised; read them for your area.
- **Pictures:** made by `scripts/diagrams/careers.py`; the normal day is an illustration, not survey data.
- **Written:** 2026-12-09. Reported, not lived.
