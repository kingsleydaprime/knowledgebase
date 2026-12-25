---
id: fb5d7146-755c-45eb-9fed-4b07b1629424
---

# Mobile Developer

**A mobile developer builds the apps you install on your phone: your bank's app, the ride-hailing app, the app you order food with.**

## Before you start
<!-- bite: 3f9e9511-6ec0-45ac-8f89-7956c5545325 -->

You've read [[tech-careers/03-frontend-developer-and-design-engineer|Frontend Developer and Design Engineer]].

After this lesson you will be able to:

- describe a mobile developer's normal day;
- say what the hiring numbers show about mobile jobs, and why;
- explain why Nigerian apps are built for Android first;
- list the skills the job needs, in order, with the vault's lessons for each;
- describe the project that proves you can do the job.

## What a mobile developer is
<!-- bite: 923cf9a9-02b7-4efb-bd1b-afbece6be9c7 -->

Most Nigerians reach the internet through a phone, not a laptop. Somebody builds the apps on those phones. Is that still a good job to aim for? Mobile developers build the screens, connect them to the company's servers, and make the app work when the network is weak, the battery is low and the phone is three years old.

There are two kinds of phone to build for: **Android** (Google's system, on Tecno, Infinix, Samsung and most phones here) and **iOS** (Apple's system, on iPhones). A mobile developer either builds **native** apps, one for each system in its own language, or **cross-platform** apps, one codebase that runs on both.

## Think of it like this
<!-- bite: 41811750-61d9-45e7-9f89-bc638f0e9cf9 -->

Think of a website as a shop in the market: anyone can walk in, and you can rearrange the shelves any time. A mobile app is more like a delivery van: it travels with the customer everywhere, even where there's no road (no network). And before it can leave the depot, an inspector (the app store) has to approve it, so a mistake can't be fixed in five minutes.

Where the picture stops working: a van carries goods one way. An app talks to its servers both ways, all the time, whenever the network allows.

## Terms used in this lesson
<!-- bite: 14d50a2f-4642-411b-b68f-a692766bdfe7 -->

1. **Native app**: A native app is built for one system in that system's own language: Kotlin for Android, Swift for iOS.
2. **Cross-platform**: A cross-platform framework, like Flutter or React Native, lets one codebase run on both Android and iOS.
3. **App store**: An app store (Google Play, Apple's App Store) is where users download apps; each one reviews an app before it goes live.
4. **Offline-first**: An offline-first app keeps working without a network and catches up with the server when the network comes back.
5. **Crash report**: A crash report is an automatic message the app sends when it breaks on someone's phone, saying where it broke.

## 1. A normal day
<!-- bite: 081d925c-c682-4669-9e8f-f884d1c2a940 -->

![One normal day for a mobile developer: stand-up, building a screen, testing on real phones, fixing a crash report, preparing a store release](images/tc-mobile-day.svg)

1. **9:00, stand-up.**
2. **9:30, build a screen** with an AI assistant drafting the code, then check it.
3. **13:00, test on real phones**: a cheap Android phone, an old one, a weak network. What works on the developer's phone often doesn't on the customer's.
4. **14:30, fix a crash** that came in overnight from phones you've never seen.
5. **16:00, prepare a release** for the app stores: version number, release notes, screenshots, then wait for review.

## 1. A normal day: what it tells you
<!-- bite: 4f0d0344-bab3-4ec3-b818-b1b465d83f1c -->

Building the screen is the part AI helps with most. The hard part is the phone itself: different devices, weak networks, small batteries, and a store review between you and your users. That's the knowledge employers pay a mobile developer for.

## 2. Where it's heading: fewer pure mobile jobs
<!-- bite: d2c764ba-4c2e-44e0-921b-a1334ffc9d45 -->

Indeed Hiring Lab compared US job adverts in early 2025 with early 2020:

![Indeed Hiring Lab: from early 2020 to early 2025 US postings for software engineers fell 49%, for web, iOS and Android developers more than 60%, while machine learning engineer postings rose 59%](images/tc-indeed-titles.svg)

**iOS and Android developer** adverts fell **by more than 60%**, more than software engineering as a whole (49%). It's the same story as [[tech-careers/03-frontend-developer-and-design-engineer|lesson 03]]: specialised titles fell hardest.

Part of the reason is **cross-platform**: one Flutter or React Native developer can now do what used to need an Android developer *and* an iOS developer. Part is AI, which writes ordinary screens well. And part is the end of the 2021 hiring boom.

## 2. Where it's heading: what still grows
<!-- bite: b554009c-933e-495f-9708-6a4e26860457 -->

The apps haven't gone away; people use phones more than ever. What employers want is a mobile developer who:

- can ship to **both** platforms, usually with a cross-platform framework;
- understands the **backend** the app talks to, not just the screens;
- knows the hard phone problems: offline use, battery, security, store release.

In other words: a mobile *engineer*, close to [[tech-careers/02-software-engineer|lesson 02]]'s full-stack engineer, rather than someone who only builds screens for one system.

## 3. The Nigerian angle: Android first
<!-- bite: 81943278-7e0e-4b0c-99e7-fbb8310ffd96 -->

![StatCounter, September 2026: in Nigeria about 84% of mobile web traffic came from Android phones and about 16% from iPhones](images/tc-ng-mobile-os.svg)

StatCounter measures which phones visit websites. In Nigeria in September 2026, about **84%** of mobile visits came from **Android** phones and about **16%** from **iPhones**. Build for Android first if your users are here, and test on the cheap phones most people actually own.

## 3. The Nigerian angle: jobs and the market
<!-- bite: 765a7f82-8689-4d57-916a-9ee8664112e4 -->

**Local jobs**: banks, fintechs, telecoms, logistics and delivery start-ups all have apps, and many hire Flutter or React Native developers so one team serves both platforms. Offline-first skills matter more here than in places where the network never drops.

**Remote jobs** abroad hire on the same signals as [[tech-careers/02-software-engineer|lesson 02]]: a portfolio of real apps, ideally live in a store, clear written English, working across time zones. Note that abroad, iPhones are a much bigger share of users than here, so remote roles often expect iOS too.

We haven't found a reliable, recent source for Nigerian mobile developer salaries, so this lesson doesn't quote one.

## 4. What you need to know
<!-- bite: 994e0d01-19be-42da-bd63-e6914993853e -->

![The route through the vault for mobile: fundamentals, what makes mobile different, lifecycle and UI, offline data and networking, performance and release, then one framework deeply](images/tc-mobile-route.svg)

Learn them in the order the picture shows; the next part lists each one with its lesson.

## 4. What you need to know, in order
<!-- bite: 97d1a2f4-904a-4b93-a440-d398da9797af -->

1. [[programming-fundamentals/index|Programming Fundamentals]] and [[git/index|Git]].
2. [[mobile/01-what-makes-mobile-different|What makes mobile different]] and [[mobile/02-the-two-platforms|the two platforms]].
3. [[mobile/03-the-app-lifecycle|The app lifecycle]], [[mobile/04-declarative-ui|declarative UI]], [[mobile/05-state-and-architecture|state]] and [[mobile/06-navigation|navigation]].
4. [[mobile/07-data-and-offline-first|Offline-first data]], [[mobile/08-networking-on-mobile|networking]] and [[mobile/09-permissions-and-privacy|permissions]].
5. [[mobile/11-performance-and-battery|Performance and battery]], [[mobile/12-security-on-device|security]] and [[mobile/13-release-and-distribution|release]].
6. [[mobile/14-native-vs-cross-platform|Native vs cross-platform]], then **one framework deeply**: [[mobile/frameworks/flutter/index|Flutter]] or [[mobile/frameworks/react-native/index|React Native]] for most Nigerian jobs, or [[mobile/frameworks/android/index|Android]] / [[mobile/frameworks/ios/index|iOS]] native.
7. Enough [[backend/index|Backend]] to build the server your app talks to.

## 5. How people get in
<!-- bite: e57c5c55-c139-4bf8-8012-40e511061a7a -->

**Straight in** as a junior mobile developer, or through frontend: a React developer can move to React Native with little new to learn.

**The proof project:** one app, **live in a store** (Google Play is cheaper and faster to get into), that real people use. It should:

1. work offline for its main task and catch up when the network returns;
2. talk to a backend you built, with sign-in;
3. run well on a cheap Android phone (show the numbers: start-up time, app size);
4. report crashes, and show you fixed at least one;
5. come with a short write-up of the hardest phone problem you solved.

## 5. How people get in: interviews
<!-- bite: 47529ad1-cc52-439e-8d85-8b05d7fb12f3 -->

The vault's [[mobile/projects|Mobile projects]] give you smaller builds to start with, and [[mobile/interview/index|Mobile interview prep]] has the questions the mobile round asks: lifecycle, state, offline sync, performance.

An app in the store says more than any certificate: it proves you got through the whole process, including the store's review.

## Common pitfalls
<!-- bite: e76ceaf2-3715-4d4f-b3e4-719608d2a2de -->

1. **Testing only on your own phone.** Your users have cheaper phones and worse networks. Test on theirs.
2. **Ignoring offline.** In Nigeria the network drops. An app that shows a blank screen when it does loses users.
3. **Screens only.** Learn the backend your app talks to; employers want people who see the whole system.
4. **Never shipping.** An app that never reached a store proves less than a small one that did.

## Check your understanding
<!-- bite: 62f44b0e-50da-42ec-b291-3104c3bdff80 -->

1. <!-- q: mcq id="d35b39c7" -->
   A Nigerian bank is building its first app and can only afford one mobile team. Which choice fits best?

   - [ ] an iOS-only native app
   - [ ] two separate native teams
   - [x] a cross-platform app (Flutter or React Native) tested hard on cheap Android phones
   - [ ] a desktop app

   <details><summary>Answer</summary>

   Cross-platform, tested on cheap Android phones: one team covers both systems, and most of the bank's customers are on Android.

   </details>

2. <!-- q: exact id="18a04caf" answer="84" accept="84%" -->
   StatCounter measured which phones visited websites in Nigeria in September 2026: Android 84.2%, iOS 15.7%. To the nearest whole number, what percentage came from Android phones?

   <details><summary>Answer</summary>

   84%.

   </details>

3. <!-- q: open id="c31e0fc1" -->
   Indeed found iOS and Android developer adverts in the US fell by more than 60% from early 2020 to early 2025. Give two reasons from this lesson.

   <details><summary>Answer</summary>

   Any two of: cross-platform frameworks let one developer cover both systems; AI writes ordinary screens well; the 2021 hiring boom ended.

   </details>

## Check your understanding: more questions
<!-- bite: 2aad150b-fa91-440a-9b9e-7b3dfeee1c97 -->

1. <!-- q: open id="07e88774" -->
   What does "offline-first" mean, and why does it matter more in Nigeria than in some other countries?

   <details><summary>Answer</summary>

   The app keeps working without a network and catches up with the server when the network returns. It matters more where the network often drops or data is expensive.

   </details>

2. <!-- q: open id="95080815" -->
   Why does an app live in a store prove more than one that only runs on your laptop?

   <details><summary>Answer</summary>

   It shows you finished the whole process: building, testing on real devices, signing, the store's review and release, and that real people can install it.

   </details>

## Before moving on
<!-- bite: 71427ad4-0dab-4420-86eb-4e8291318099 -->

You can describe a mobile developer's day, explain why pure mobile jobs fell and what employers want instead, explain Android-first for Nigeria, list the route through the vault, and describe a proof project.

**Next:** [[tech-careers/05-game-developer|Game Developer]]: making games for a living, the most loved and the most unstable corner of software.

## About this lesson
<!-- bite: 6a043069-89ce-4e81-9728-1d0de4a8c514 -->

- **Level:** beginner. Part of [[tech-careers/index|Tech Careers]].
- **Sources:** Indeed Hiring Lab, Brendon Bernard, [*The US Tech Hiring Freeze Continues*](https://www.hiringlab.org/2025/07/30/the-us-tech-hiring-freeze-continues/), 30 July 2025 (iOS and Android developer postings "down by over 60%", software engineers −49%, early 2020 to early 2025). StatCounter, [mobile operating system market share, Nigeria](https://gs.statcounter.com/os-market-share/mobile/nigeria) (Android 84.21%, iOS 15.67%, September 2026; share of mobile web page views, which moves a few points month to month). Checked 2026-12-09.
- **Not checked:** Nigerian salary figures; none quoted. The BLS doesn't count mobile developers separately (they're inside "software developers", [[tech-careers/02-software-engineer|lesson 02]]).
- **Pictures:** made by `scripts/diagrams/careers.py`; the normal day is an illustration, not survey data.
- **Written:** 2026-12-09. Reported, not lived.
