---
id: a3d681d0-2eee-4f9e-a7e6-269919a55fab
---

# XR and Spatial Computing Engineer

**An XR (extended reality) engineer builds software for headsets and smart glasses: virtual worlds you step into, or digital objects placed on top of the real world.**

## Before you start
<!-- bite: 283be61a-95c3-4cd9-8979-adc7291cd29c -->

You've read [[tech-careers/05-game-developer|Game Developer]].

After this lesson you will be able to:

- explain what XR, VR, AR and spatial computing mean, and what an XR engineer does;
- describe their normal day;
- say what the latest numbers show, and why this is a bet;
- list the route through the vault, which runs mostly through game development and graphics;
- describe a proof project.

## What an XR engineer is
<!-- bite: 194f0ec5-53d1-4988-b234-014d3f5c88ef -->

Headsets and smart glasses put software into the space around you. Is building for them a real job yet, or still a bet? Today most paid XR work is **training** (practising surgery, fixing an engine, handling a fire safely), **design** (walking through a building before it's built) and **games**.

The words:

1. **VR (virtual reality)**: a headset replaces what you see with a computer-made world.
2. **AR (augmented reality)**: digital things appear on top of the real world, through glasses or a phone camera.
3. **MR (mixed reality)**: digital things that respond to the real room, like a ball that bounces off your real table.
4. **Spatial computing**: the general idea of software that understands and uses the space around you; Apple uses it for Vision Pro.

## Think of it like this
<!-- bite: ced25df1-33eb-4296-a83c-6f5f7867803b -->

Think of a flight simulator. Airlines train pilots in a full-size cockpit that moves, because crashing a simulator costs nothing. XR brings that idea to a headset that costs far less: a trainee electrician can practise on a virtual high-voltage panel before touching a real one.

An XR engineer builds those simulators, mostly with the same tools game developers use.

Where the picture stops working: a flight simulator is a whole room. XR has to fit into a small device on someone's head, running on a battery, without making them sick.

## Terms used in this lesson
<!-- bite: f0909bbb-a2c4-4408-a234-c963e85e045e -->

1. **Headset**: A headset is a device worn over the eyes, with screens and sensors, that shows a virtual or mixed world.
2. **Smart glasses**: Smart glasses look like ordinary glasses and add a camera, speakers, an AI assistant, and sometimes a small display.
3. **Frame rate**: Frame rate is how many pictures per second the device draws; in a headset, a low frame rate makes people feel sick.
4. **Hand tracking**: Hand tracking means the device's cameras follow your hands, so you can touch and grab virtual things without a controller.
5. **Motion sickness**: Motion sickness in XR happens when what your eyes see and what your inner ear feels don't match.

## 1. A normal day
<!-- bite: 98742195-897b-47f7-a188-9e2154c58c0f -->

![One normal day for an XR engineer: stand-up, building a training scene in a game engine, testing in the headset, fixing what makes users dizzy, a session with the client's trainers](images/tc-xr-day.svg)

1. **9:00, stand-up.**
2. **9:30, build a training scene** in Unity: shutting down a factory machine safely.
3. **13:00, test in the headset.** It looks fine on the monitor; in the headset, a control is too far to reach.
4. **14:00, fix the dizziness**: the frame rate drops when parts move. Simplify the model.
5. **15:30, session with the client's trainers**: does the training match the real procedure, step by step?

## 1. A normal day: what it tells you
<!-- bite: 03af0d85-7243-42dd-a224-374a896c67e7 -->

It's **game development with a body in the loop** ([[tech-careers/05-game-developer|lesson 05]]). Frame rate and comfort aren't polish here; they decide whether people can use it at all. And the client's real-world procedure matters as much as the code.

## 2. Where it's heading: glasses, not headsets
<!-- bite: 833091f8-5d5a-4c5f-b3f3-eb3435d0b847 -->

![IDC: worldwide XR device shipments grew 44.4% in 2025, driven by smart glasses, while shipments of Meta's Quest headsets fell 42.3%; IDC forecasts 33.5% growth in 2026](images/tc-idc-xr.svg)

IDC, which counts devices shipped, found XR devices grew **44.4%** in 2025, but almost all of that was **smart glasses**. Shipments of Meta's **Quest headsets**, the best-selling VR headsets, **fell 42.3%**. IDC forecasts **33.5%** growth in 2026, and expects glasses with displays to overtake headsets by 2027.

In words: the devices are changing shape, from heavy headsets towards everyday glasses with AI built in.

## 2. Where it's heading: why it's a bet
<!-- bite: fe361454-69dd-4d13-8f35-0a7c7e38fe6f -->

**There's no official count of XR jobs**, and the field has been through hype and cuts before: big companies spent heavily on "the metaverse" and then pulled back.

What's steady is **training and industry**: companies pay for XR when it saves money or prevents accidents. Consumer XR is the bet: if glasses become as common as phones, the people who know how to build for them will be in demand, and there are few of them.

So treat XR as **a specialisation on top of game development or graphics**, not a first career on its own. Those skills pay anyway, whichever way XR goes.

## 3. What you need to know
<!-- bite: 22fa5de4-6642-406f-b76f-19a77680a980 -->

![The route to XR engineering: programming and vector maths, the game development core and 3D space, computer graphics, Three.js or a game engine, the 3D frame budget, then XR itself (not in the vault yet)](images/tc-xr-route.svg)

Learn them in the order the picture shows; the next part lists each one with its lesson.

## 3. What you need to know, in order
<!-- bite: 27bfb1e2-792b-4f40-9b72-2a688e6bd976 -->

1. [[programming-fundamentals/index|Programming Fundamentals]] and [[mathematics/04-linear-algebra/index|vectors and matrices]].
2. [[game-development/index|Game Development]] core: the loop, input, then [[game-development/20-space-and-transforms|3D space and transforms]] and [[game-development/22-3d-cameras-and-character-controllers|3D cameras]].
3. [[computer-graphics/index|Computer Graphics]]: how 3D is drawn, and [[game-development/21-the-3d-rendering-pipeline|the 3D rendering pipeline]].
4. One tool deeply: [[frontend/frameworks/threejs/index|Three.js]] (WebXR in the browser), [[game-development/engines/unity/index|Unity]] or [[game-development/engines/unreal/index|Unreal]].
5. [[game-development/23-graphics-for-games-1-the-3d-frame-budget|The 3D frame budget]]: XR is the strictest frame budget there is.
6. XR itself: headsets, hand tracking, comfort and design for 3D interfaces. **Not in the vault yet.**

## 4. How people get in
<!-- bite: 53fc4a78-9dee-4484-ac28-2763e8de6bdf -->

**Usually from game development or 3D graphics.** Most XR engineers were game developers, Unity developers or graphics programmers first. Some come from design (3D interfaces) or from an industry like medicine or engineering, building training for their own field.

**The proof project:** one short XR experience that teaches or does something real:

1. a training task in a headset (or WebXR in a browser, which needs no headset to share), five minutes long;
2. runs at a steady frame rate on the target device, with the numbers;
3. comfortable: no sudden camera moves, controls within reach;
4. tested on a few people who've never used XR, with notes on what confused them;
5. a video of it in use.

## 5. The Nigerian angle
<!-- bite: 283939b3-b2a7-4e55-b9b5-5fca85444663 -->

**Very few local XR jobs yet.** Headsets are expensive here, so few consumers own them. The local openings are in **training and education** (medical schools, oil and gas safety, engineering), museums and culture, and agencies building for clients abroad.

**Phone AR is closer to home**: AR that runs on an ordinary Android phone (try-on, product views, educational models) reaches Nigerian users without a headset.

**Remote and outsourced work**: XR studios abroad hire Unity developers remotely, and the skills overlap heavily with game development ([[tech-careers/05-game-developer|lesson 05]]), which has a small but real Nigerian industry.

We haven't found a reliable source for Nigerian XR salaries, so this lesson doesn't quote one.

## Common pitfalls
<!-- bite: 717a72f8-5215-463a-94af-fd3951cada69 -->

1. **XR as a first specialism.** Learn game development or graphics first; XR sits on top.
2. **Ignoring comfort.** If it makes people sick, nothing else matters.
3. **Only building demos.** Training that solves a real problem for a real organisation is what gets paid.
4. **Betting on one device.** Devices change fast. Learn the ideas (3D, frame budgets, interaction) that carry across.

## Check your understanding
<!-- bite: f591c31d-ec2f-4985-9970-704839445349 -->

1. <!-- q: mcq id="3f4ff352" -->
   A trainee wears glasses that show arrows on top of a real engine, pointing to the next bolt to remove. Which kind of XR is this?

   - [ ] VR
   - [x] AR
   - [ ] neither
   - [ ] a flight simulator

   <details><summary>Answer</summary>

   AR (augmented reality): digital things shown on top of the real world.

   </details>

2. <!-- q: mcq id="43ebcde5" -->
   IDC found XR devices grew 44.4% in 2025 while Meta's Quest headsets fell 42.3%. What drove the growth?

   - [ ] VR headsets
   - [x] smart glasses
   - [ ] game consoles
   - [ ] phones

   <details><summary>Answer</summary>

   Smart glasses. Headset shipments fell sharply; glasses grew fast enough to lift the whole market.

   </details>

## Check your understanding: more questions
<!-- bite: ce30a106-6648-46fc-8937-53e9d63e102b -->

1. <!-- q: open id="72cf900a" -->
   Why is frame rate more important in a headset than on a phone screen?

   <details><summary>Answer</summary>

   In a headset, a low or uneven frame rate makes what your eyes see disagree with what your inner ear feels, which causes motion sickness. On a phone it's just less smooth.

   </details>

2. <!-- q: open id="f57d76fa" -->
   This lesson calls XR a specialisation, not a first career. Why?

   <details><summary>Answer</summary>

   There's no steady count of XR jobs, and the field has been through hype and cuts. Its skills are game development and graphics, which pay anyway; XR on top of them is a bet that can pay off without risking everything.

   </details>

3. <!-- q: open id="260fbc71" -->
   Name one kind of XR work that already reaches Nigerian users without a headset.

   <details><summary>Answer</summary>

   Phone AR: try-on, product views or educational 3D models running on ordinary Android phones. (WebXR in a browser also works.)

   </details>

## Before moving on
<!-- bite: dd193e21-a14e-40bf-aa17-f2df01ef4dbc -->

You can explain XR's terms and an XR engineer's job, describe their day, read IDC's numbers, explain why this is a bet, list the route through the vault, and describe a proof project.

**Next:** [[tech-careers/21-quantum-computing-engineer|Quantum Computing Engineer]]: an even bigger bet, with an even bigger gap between jobs and people.

## About this lesson
<!-- bite: 291cf8f1-f856-4001-aa36-139872b405ce -->

- **Level:** beginner. Part of [[tech-careers/index|Tech Careers]].
- **Sources:** IDC, [*XR Market Grew 44.4% in 2025 as Smart Glasses Redefine the Category*](https://www.idc.com/resource-center/press-releases/xr-market-grew-44-4-in-2025-as-smart-glasses-redefine-the-category/), 23 March 2026 (XR shipments +44.4% in 2025; Meta's Quest shipments −42.3%; Meta 72.2% share; 33.5% growth forecast for 2026; glasses with displays expected to overtake VR and MR headsets by 2027). Checked 2026-12-09.
- **Not checked:** a widely repeated claim that "75% of Fortune 500 companies use VR for training" (no source found; not used). Nigerian salary figures; none quoted. No official count of XR jobs.
- **Pictures:** made by `scripts/diagrams/careers.py`; the normal day is an illustration, not survey data.
- **Written:** 2026-12-09. Reported, not lived.
