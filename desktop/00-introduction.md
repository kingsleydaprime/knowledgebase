---
id: 4ef8c6a8-e163-4815-ae35-7d5f178e9215
---

# Introduction to Desktop

**Desktop development is building apps you install on a computer, rather than apps that run in a web browser.**

## Before you start
<!-- bite: 0b5e8946-0651-4f64-aa19-63a9152a4502 -->

Bring some [[frontend/index|Frontend]] and [[backend/index|Backend]] experience, since a desktop app is both of those in one place. This subject assumes you already know what a screen and a piece of logic are. It does not assume you have shipped an installed app before, because the core lessons explain that side from the start.

By the end of this lesson you can:

- say what desktop development is, in your own words;
- name the parts of the core route and how far each part is written;
- say that separate framework subjects exist beneath this core;
- know what the first core lesson covers.

## What desktop development is
<!-- bite: e6b07e48-7554-4ec8-a2b5-1b81e24ed427 -->

A desktop app has much the same two halves as a web app, except both halves run on the user's own computer.

Desktop development is building apps that run on the user's computer, from editors and design tools to communication apps and anything that needs the file system, hardware access, or to work offline. What is genuinely different from the web is getting the app there and keeping it up to date. You send your app to machines you do not control, running different systems in versions you did not choose, and you cannot update them all at once the way you can update a website.

There are three broad ways to build one: put a web page inside an app window, use each operating systems own controls, or draw everything yourself. Beneath this core subject sit five framework subjects, Electron, Tauri, Qt, .NET and each platforms own tools.

## Think of it like this
<!-- bite: d6fb20ba-1435-47f5-8bbc-fe72a58cfba7 -->

Think of the difference between renting a market stall you can fix overnight and delivering a food cart to a customer's own street. With the website, you change the stall once and everyone sees the change. With the cart, copies sit in many places you do not control, each customer uses them differently, and getting a fix onto every cart takes real work.

**Where the analogy stops working:** a cart does not need the operating system to trust it before it may open, and it does not warn customers about unsigned parts. Signing, installers and automatic updates are software problems with no simple street-level picture, which is why they take up so much of this subject.

## What you'll learn in this subject
<!-- bite: 601491df-e9d7-4c10-bc70-f48d67c08eb8 -->

The core route falls into five parts. [[desktop/01-what-desktop-development-is|Lesson 01]] is written; [[desktop/02-how-a-desktop-app-runs|lessons 02]] onward are still coming soon.

- **How a Desktop App Works**: what differs from the web and how an app starts and responds.
- **The Apps Insides**: separate parts talking to each other, local files and data, settings, working offline, and reaching a server.
- **The Machine Around the App**: system facilities, printing, hardware devices, copying and dragging between apps.
- **Quality**: accessibility, themes, languages, security, testing, performance, logs and crash reports.
- **Shipping**: packaging, installers, signing, automatic updates, stores, and choosing a stack.

The framework subjects beneath the core each build the same counter app for a roadside food seller, so they can be compared. This core introduction does not duplicate their introductions or their routes.

## Check your understanding
<!-- bite: ebf14cc1-d9d4-41e7-bb9a-2ddc738252c9 -->

Try each one before you open the answer.

1. <!-- q: mcq id="bda25312" -->
   Why is a desktop app harder to keep up to date than a website?
   - [x] Copies sit on machines you do not control, so a release cannot reach everyone at once
   - [ ] Desktop apps have no screens or logic of their own
   - [ ] Websites never need to be updated

   <details><summary>Answer</summary>

   The app lives on many machines in versions you did not choose. Getting a fix onto all of them, and supporting old versions meanwhile, is a first-class problem here.

   </details>

2. <!-- q: gap id="dfa10cb4" answers="planned" -->
   This core subject has one written lesson so far, and the route after it is ___ rather than finished lessons.

   <details><summary>Answer</summary>

   Planned. [[desktop/01-what-desktop-development-is|Lesson 01]] is written. The later core lessons are still coming soon.

   </details>

3. <!-- q: open id="eab15c0f" -->
   In your own words, what sits beneath this core subject, and why is it taught separately?

   <details><summary>Answer</summary>

   Model answer: five framework subjects sit beneath the core, each with its own introduction. The core teaches the shared ideas once; each framework subject then shows how its tool does them.

   </details>

## Before moving on
<!-- bite: 9809c439-8180-46c5-9cd3-5093809c7fac -->

**Done when** you can summarise desktop development in your own words: how it differs from the web, the five parts of the core route, and which parts are still planned.

**Next:** [[desktop/01-what-desktop-development-is|01 — What Desktop Development Is]] is the first core lesson and the one written lesson so far.

## Related
<!-- bite: 3ff65394-0594-4730-a553-fe1d68ea2b8a -->

- [[desktop/index|Desktop]] — the core subject index, with the lesson list and its honest stub marks.
- [[desktop/01-what-desktop-development-is|01 — What Desktop Development Is]] — the first core lesson after this introduction.

## About this lesson
<!-- bite: b2972271-dbdd-43dd-9703-8aac2b2aa499 -->

**Level:** for readers who already have some web experience. **Covers:** what desktop development is, the five-part core route, and the stub honesty around it. The framework subjects beneath the core are mentioned only to say they exist. **Sources:** the [[desktop/index|subject index]] for the definition, route and stub marks, and [[desktop/01-what-desktop-development-is|01 — What Desktop Development Is]] for the opening distinction.
