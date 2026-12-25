---
id: 2842fe5d-d8f4-4d27-a29c-cb8f46d60618
---

# Introduction to Qt

**Qt is a long-established cross-platform toolkit for desktop apps, written with real platform controls, mainly in C++ and also available first-class from Python.**

## Before you start
<!-- bite: dd07aad3-da2d-4d7b-bc6b-7c396d852990 -->

The ideas behind every desktop framework are taught once in the core material: start with [[desktop/index|Desktop]] for what a desktop app is and how it differs from a website. The next lesson, 01 — Installing and Setting Up Qt, is planned around the language and tools Qt needs, an editor, and the `mama-put-till` project, with a check that an empty window opens.

This is intermediate moving to advanced work. Qt has two working languages — C++ as the home ground, and Python through first-class bindings, an official one and a third-party one. [[desktop/frameworks/qt/01-installing-and-setting-up-qt|Lesson 01]] sets up whichever you choose, so decide which you will use before you get there.

By the end of this lesson you can:

- say what Qt is for, in your own words;
- name the route through this subject, from setting up to shipping;
- say what you will build: Mama Put Till, the counter app for a roadside food seller;
- know what to ready before [[desktop/frameworks/qt/01-installing-and-setting-up-qt|lesson 01]]: core reading, your language route, tools and editor.

## What Qt is
<!-- bite: 2b4fe8ea-7e93-4aac-9edf-dc632a024c7e -->

Qt sits on the desktop core — display half and logic half on the user's computer — with the toolkit supplying real native widgets: the platform's own controls, with their accessibility and feel, rather than a web page or a custom drawing. That is what separates Qt from the web-renderer approaches.

Qt has two interface models. The classic control model suits tool-shaped, information-dense applications; the declarative model, `QML`, suits animated, touch-friendly and embedded interfaces. Its signals and slots are its most-copied idea: a decoupled, type-checked observer pattern predating most web reinventions. Qt is also more than an interface toolkit — broader facilities for networking, threads, data and testing make it closer to a platform.

When is Qt chosen? For mature, information-dense tools; for industrial and embedded control screens where a bundled browser is not an option; and for Python developers wanting a genuinely native app. Honest warnings: a smaller ecosystem than the web approaches, and licensing that needs attention before you build a product — the free form carries obligations around relinking, the commercial form removes them.

## Think of it like this
<!-- bite: 12dc6ed6-2f41-4f92-89da-c4f3a5343c20 -->

Think of a market hall of standard stalls, each selling one kind of thing with fittings the hall provides. When a stallholder needs something, they ring a bell; whoever agreed to answer that bell comes over. Stallholders need only know what each bell means, not each other's names.

That is Qt's signals and slots: one part announces something happened, interested parts respond, without tight wiring between them.

**Where the analogy stops working.** A bell says nothing about rental terms. Qt's licence and its two interface models are choices the analogy does not show; later lessons handle them.

## The key ideas, before you start
<!-- bite: 42ecadad-0e07-4012-9a20-71a29d48df07 -->

Five ideas carry the whole subject. You don't need to remember them yet; each one gets its own lesson, named in brackets.

1. **Qt draws real controls.** Buttons, lists and text boxes are proper controls, arranged by layouts that resize with the window ([[desktop/frameworks/qt/03-windows-and-layout|lesson 03]]).
2. **There are two ways to build a screen.** Classic widgets suit busy tools like the till; QML, a markup language, suits animated and touch screens ([[desktop/frameworks/qt/02-your-first-qt-app|lesson 02]] and [[desktop/frameworks/qt/03-windows-and-layout|lesson 03]]).
3. **Parts talk through signals and slots.** One part announces that something happened, such as a dish being added, and any part connected to it responds, without the two knowing each other ([[desktop/frameworks/qt/07-state-and-data-flow|lesson 07]]).
4. **C++ or Python, the same toolkit.** Qt's home language is C++, and Python reaches the same classes through first-class bindings, so you pick one at setup ([[desktop/frameworks/qt/01-installing-and-setting-up-qt|lesson 01]]).
5. **Check the licence before you sell.** The free licence comes with obligations about how you ship, and the paid one removes them, so it matters when you package the app ([[desktop/frameworks/qt/26-packaging-and-installers|lesson 26]]).

## What you'll learn in this subject
<!-- bite: c622a382-922d-4908-ac23-0337f868acf1 -->

This subject builds one real app from the first lesson to the last: **Mama Put Till**, the counter app for the roadside food seller whose backend the backend frameworks build. It takes orders with no internet, prints receipts, shows the kitchen new orders live, and syncs to the Mama Put API — its application programming interface, the service the till talks to — when the connection comes back. Every desktop framework builds it in the same order, so they compare.

The lessons, in order:

- **Getting set up, then the first window:** installing and setting up; your first Qt app and one click's journey from mouse to code; windows and layout; input and shortcuts; menus and the tray; structuring the app.
- **The till's insides:** state and data flow; the app's split and messages across it; local data; settings and files; talking to the Mama Put service; offline orders, conflicts and retries.
- **The counter:** taking orders, payments, printing receipts, the live kitchen screen, notifications.
- **Quality:** accessibility, themes and high-density screens, security, testing the logic and through the real windows, performance and size, logs and crash reports.
- **Shipping:** packaging and installers, code signing, safe self-updating, automated builds for every platform.

Most of those lessons are still coming soon.

## Check your understanding
<!-- bite: fae4554c-788b-4ee9-af2b-81277766e131 -->

Try each one before you open the answer.

1. <!-- q: mcq id="30480d98" -->
   In one toolkit, a button announces that it was clicked without knowing who reacts, and interested parts connect themselves to that announcement. What is this mechanism called in Qt?

   - [x] Signals and slots
   - [ ] Data binding to a view-model
   - [ ] A preload bridge script

   <details><summary>Answer</summary>

   Signals and slots. The button emits a signal; whoever has connected a slot responds, without the button needing to know them.

   </details>

2. <!-- q: open id="d95cf118" -->
   In your own words, what will you build across this subject, and what is it for?

   <details><summary>Answer</summary>

   Mama Put Till, the counter app for a roadside food seller: it takes orders with no internet, prints receipts, shows the kitchen new orders live, and syncs to the Mama Put API when the connection returns.

   </details>

3. <!-- q: gap id="b341721f" answers="before" -->
   Check Qt's licence ___ building a product on it, not after.

   <details><summary>Answer</summary>

   Before. The free community form and the paid commercial form differ in what they require, so the choice belongs at the start of the project.

   </details>

## Before moving on
<!-- bite: 437af4d2-801b-4eca-bfad-cec6c9705a09 -->

**Done when** you can summarise this subject in your own words: what Qt is for, the route from setting up to shipping, and the Mama Put Till app you will build — and you know what [[desktop/frameworks/qt/01-installing-and-setting-up-qt|lesson 01]] will ask you to ready for your chosen language.

**Next:** [[desktop/frameworks/qt/01-installing-and-setting-up-qt|01 — Installing and Setting Up Qt]] gets the tool working. That lesson is still a stub, so expect a planned lesson there rather than a written one.

## Related
<!-- bite: b3fbfd55-ffda-4c95-af0d-dbeca5491e45 -->

- [[desktop/frameworks/index|All desktop frameworks]] · [[desktop/frameworks/qt/index|Qt subject index]]
- [[desktop/frameworks/qt/01-installing-and-setting-up-qt|01 — Installing and Setting Up Qt]]
- [[desktop/index|Desktop]]: the core ideas this subject builds on

## About this lesson
<!-- bite: 2bcf9943-d40e-4273-b193-1a468949c00a -->

**Level:** intermediate to advanced. **Covers:** what Qt is, why it exists, and the route through this subject only. **Sources:** the [[desktop/frameworks/qt/index|Qt subject index]] for the definition and lesson route, its source line citing the Qt documentation, and the planned 01 stub for what to ready before it. Most lessons on that route are still stubs.
