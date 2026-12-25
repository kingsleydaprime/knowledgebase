---
id: 162c3b7b-4bd6-48a4-8dbf-fd4635da0ee4
---

# Introduction to Tauri

**Tauri is a way of building a desktop app whose interface is a web page shown in the operating system's own webview, while the logic behind it is written in Rust.**

## Before you start
<!-- bite: 10b39daa-05ac-4d6f-8fae-c57197812561 -->

The ideas behind every desktop framework are taught once in the core material: start with [[desktop/index|Desktop]] for what a desktop app is and how it differs from a website. The next lesson, 01 — Installing and Setting Up Tauri, is planned around the language and tools Tauri needs, an editor, and the `mama-put-till` project, with a check that an empty window opens.

This is intermediate work, and the entry fee is plain: you need some Rust — not deep Rust, but the parts the later lessons use for the commands the interface calls. It is the current recommendation for new desktop work by a web developer: comfortable with a web interface, new to Rust behind it.

By the end of this lesson you can:

- say what Tauri is for, in your own words;
- name the route through this subject, from setting up to shipping;
- say what you will build: Mama Put Till, the counter app for a roadside food seller;
- know what to ready before [[desktop/frameworks/tauri/01-installing-and-setting-up-tauri|lesson 01]]: core reading, some Rust readiness, tools and editor.

## What Tauri is
<!-- bite: 4c0af713-800a-4b22-95cb-f2e4f2ec5a21 -->

Tauri sits on the desktop core: display half and logic half on the user's computer, the display half a web page, the logic half in Rust. A web frontend — any of them — calls exposed Rust functions across that boundary.

Why does it exist? Among the web-renderer frameworks, it answers the size objection. Electron bundles a whole browser into every app; Tauri reuses the webview already on the machine, so its programs are roughly 5–15 megabytes against Electron's 120–200. Security follows the same shape: the frontend can call only exposed commands — allowlist-based by design, stronger than settings you must switch on elsewhere.

The honest price comes first: you have swapped "bundle one browser" for "test against three". Each operating system supplies a different webview engine, weakest on Linux, and browser-compatibility problems come back. You also need some Rust if you have only written TypeScript. Choose Tauri when you want a web interface, a small program and a locked-down boundary, accepting three-way testing as the cost.

## Think of it like this
<!-- bite: e85d2737-03f5-4131-b0ac-33e60ba07923 -->

Think of a small food stall inside an existing market hall. The hall provides seating and lights — you build none of that. Behind the counter is your own kitchen, and the menu lists exactly what it will hand over. Customers order from the menu; they cannot wander in and cook.

Your web page is counter and menu. The hall's seating is the operating system's webview, already on the machine. The kitchen is the Rust side; the menu is the short exposed list.

**Where the analogy stops working.** Halls differ, and so do webviews: a page may shift between them, so you test all three. The wiring between page and kitchen is a later-lesson topic, not something the hall provides.

## The key ideas, before you start
<!-- bite: 2a6dceef-8e2f-45a4-b38a-6e9c52ae37fd -->

Five ideas carry the whole subject. You don't need to remember them yet; each one gets its own lesson, named in brackets.

1. **The page is shown in the computer's own webview.** That keeps the program small, but each operating system's webview is different, so you test on all three ([[desktop/frameworks/tauri/02-your-first-tauri-app|lesson 02]], [[desktop/frameworks/tauri/22-testing-1|lesson 22]] and [[desktop/frameworks/tauri/24-performance-and-size|lesson 24]]).
2. **The logic is Rust, called by name.** The page asks for a Rust command such as "save this order" and gets the answer back ([[desktop/frameworks/tauri/08-processes-threads-and-ipc|lesson 08]]).
3. **The page can only do what you allow.** Every command and permission is on a list you write, and anything not on the list is refused ([[desktop/frameworks/tauri/21-security|lesson 21]]).
4. **Slow work stays away from the window.** Saving orders or talking to the server runs on the Rust side, so the till never freezes mid-order ([[desktop/frameworks/tauri/08-processes-threads-and-ipc|lesson 08]]).
5. **Shipping is part of the job.** An installer, a signature so the operating system trusts the program, and automatic updates are what turn your project into an app a seller can use ([[desktop/frameworks/tauri/26-packaging-and-installers|lesson 26]] to [[desktop/frameworks/tauri/28-auto-update|lesson 28]]).

## What you'll learn in this subject
<!-- bite: ff9a5e94-be2e-4804-a051-6a0829b90b76 -->

This subject builds one real app from the first lesson to the last: **Mama Put Till**, the counter app for the roadside food seller whose backend the backend frameworks build. It takes orders with no internet, prints receipts, shows the kitchen new orders live, and syncs to the Mama Put API — its application programming interface, the service the till talks to — when the connection comes back. Every desktop framework builds it in the same order, so they compare.

The lessons, in order:

- **Getting set up, then the first window:** installing and setting up; your first Tauri app and one request's journey from page to Rust side and back; windows and layout; input and shortcuts; menus and the tray; structuring the app.
- **The till's insides:** state and data flow; the app's split and messages across it; local data; settings and files; talking to the Mama Put service; offline orders, conflicts and retries.
- **The counter:** taking orders, payments, printing receipts, the live kitchen screen, notifications.
- **Quality:** accessibility, themes and high-density screens, security, testing the logic and through the real windows, performance and size, logs and crash reports.
- **Shipping:** packaging and installers, code signing, safe self-updating, automated builds for every platform.

## Check your understanding
<!-- bite: 5c2a66e9-0781-419a-af19-6d7b0a190271 -->

Try each one before you open the answer.

1. <!-- q: mcq id="19dc3cbd" -->
   A web page in an app may call the logic side only through functions the developer explicitly exposed. What kind of security design is that?

   - [x] Allowlist-based: only listed things can be called
   - [ ] Open by default: everything is call-able unless blocked
   - [ ] No boundary: the page and the logic share everything

   <details><summary>Answer</summary>

   Allowlist-based. Only the exposed commands can be reached from the frontend, which is Tauri's security shape.

   </details>

2. <!-- q: open id="b0f1f78c" -->
   In your own words, what will you build across this subject, and what is it for?

   <details><summary>Answer</summary>

   Mama Put Till, the counter app for a roadside food seller: it takes orders with no internet, prints receipts, shows the kitchen new orders live, and syncs to the Mama Put API when the connection returns.

   </details>

3. <!-- q: gap id="c9f655da" answers="machine" -->
   Tauri programs stay small because the webview is already on the user's ___.

   <details><summary>Answer</summary>

   Machine. Reusing the system webview keeps programs to a few megabytes, at the cost of testing three engines.

   </details>

## Before moving on
<!-- bite: 48f48d8c-def0-4f71-be21-7e3156dd41ec -->

**Done when** you can summarise this subject in your own words: what Tauri is for, the route from setting up to shipping, and the Mama Put Till app you will build — and you know what [[desktop/frameworks/tauri/01-installing-and-setting-up-tauri|lesson 01]] will ask you to ready.

**Next:** [[desktop/frameworks/tauri/01-installing-and-setting-up-tauri|01 — Installing and Setting Up Tauri]] gets the tool working. That lesson is still a stub, so expect a planned lesson there rather than a written one.

## Related
<!-- bite: 16289276-54a2-475f-9932-2d1a57ea23e8 -->

- [[desktop/frameworks/index|All desktop frameworks]] · [[desktop/frameworks/tauri/index|Tauri subject index]]
- [[desktop/frameworks/tauri/01-installing-and-setting-up-tauri|01 — Installing and Setting Up Tauri]]
- [[desktop/index|Desktop]]: the core ideas this subject builds on

## About this lesson
<!-- bite: 10248f48-1449-451d-a782-a345d0840e2d -->

**Level:** intermediate. **Covers:** what Tauri is, why it exists, and the route through this subject only. **Sources:** the [[desktop/frameworks/tauri/index|Tauri subject index]] for the definition and lesson route, its source line citing the Tauri documentation, and the planned 01 stub for what to ready before it. Most lessons on that route are still stubs.
