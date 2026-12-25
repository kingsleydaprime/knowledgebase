---
id: daa80b3e-7a08-4deb-9119-9fb31140f013
---

# Introduction to Native

**Native development means building each desktop app with the tools its own operating system provides, rather than with one cross-platform toolkit — the best-fitting result, bought with the most repeated work.**

## Before you start
<!-- bite: 240600a9-98c9-4a55-a104-752dd15ed846 -->

The ideas behind every desktop framework are taught once in the core material: start with [[desktop/index|Desktop]] for what a desktop app is and how it differs from a website. The next lesson, 01 — Installing and Setting Up Xcode and Visual Studio, is planned around Xcode for SwiftUI and AppKit on the Mac, Visual Studio for WinUI on Windows, the `mama-put-till` project on each, and a check that an empty window opens.

This is intermediate moving to advanced work: cross-platform toolkits ask you to learn one system; this subject asks each platform's conventions where you use them.

By the end of this lesson you can:

- say what native development is for, in your own words;
- name the route through this subject, from setting up to shipping;
- say what you will build: Mama Put Till, the counter app for a roadside food seller;
- know what to ready before [[desktop/frameworks/native/01-installing-and-setting-up-native|lesson 01]]: core reading, plus the tools and editors for your target platforms.

## What Native is
<!-- bite: ddc7490e-b4e5-4016-8ee7-c48e0f6267c5 -->

There is no single tool here. This subject sits on the desktop core — the same display and logic halves — and refuses the cross-platform shortcut: the Mac app with the Mac's tools, the Windows app with Windows tools, Linux with its own native traditions. Its lessons take the stacks side by side.

It exists where fit matters more than uniformity. The cases: the app *is* the platform experience and expert users notice every convention; you need system facilities nobody wraps elsewhere; performance or size is genuinely critical; or you ship to one platform only, making cross-platform support a cost with no benefit. Accessibility, localisation and conventions then come from the platform itself.

The honest price: cost grows per platform and does not amortise — three platforms means three interfaces, pipelines, bug sets and expertise areas. The usual compromise is a shared core for the logic with a native interface per platform, the boundary where platforms genuinely differ. Among its siblings, Native trades the most work for the most platform fit.

## Think of it like this
<!-- bite: c1cd7128-4f6f-4566-a30e-b514c907c869 -->

Think of opening the same small shop in three towns, hiring builders in each who know the local code, signs and wiring. Customers feel the shop belongs there, because local rules built it.

That is the native bet: each platform's own interface tools make the app feel at home on that platform.

**Where the analogy stops working.** Shelves and stock can be identical in all three towns. Likewise the ordering logic, offline queue and data rules are the same ideas everywhere; only interface and platform wiring are redone. It is not quite "write everything three times" — the core is shared, and only the interface is built per platform.

## The key ideas, before you start
<!-- bite: defcc97d-7cb5-4b97-a1d4-57619a6a77be -->

Five ideas carry the whole subject. You don't need to remember them yet; each one gets its own lesson, named in brackets.

1. **One app per platform, each with its own tools.** The Mac version is built with Apple's tools and the Windows version with Microsoft's, side by side in every lesson ([[desktop/frameworks/native/01-installing-and-setting-up-native|lesson 01]] and [[desktop/frameworks/native/02-your-first-native-app|lesson 02]]).
2. **Share the core, rebuild the screens.** The ordering rules and offline queue are the same ideas everywhere; only the interface and the platform wiring are built again for each ([[desktop/frameworks/native/06-structuring-the-app|lesson 06]]).
3. **The platform's habits come for free.** Menus, shortcuts, screen readers and dark mode behave as each platform's users expect, because the platform supplies them ([[desktop/frameworks/native/04-input-focus-and-shortcuts|lesson 04]], [[desktop/frameworks/native/05-menus-and-the-tray|lesson 05]], [[desktop/frameworks/native/19-accessibility|lesson 19]] and [[desktop/frameworks/native/20-themes-dark-mode-and-high-dpi|lesson 20]]).
4. **Slow work stays off the screen's thread.** Saving orders or talking to the server happens elsewhere, so the till never freezes mid-order ([[desktop/frameworks/native/08-processes-threads-and-ipc|lesson 08]]).
5. **Every platform costs again.** Each one has its own tests, builds, bugs and release steps, and that cost does not shrink as you go ([[desktop/frameworks/native/22-testing-1|lesson 22]] and [[desktop/frameworks/native/29-ci-builds-for-every-platform|lesson 29]]).

## What you'll learn in this subject
<!-- bite: acce76bf-ed83-4292-bcb6-d07a7e670190 -->

This subject builds one real app from the first lesson to the last: **Mama Put Till**, the counter app for the roadside food seller whose backend the backend frameworks build. It takes orders with no internet, prints receipts, shows the kitchen new orders live, and syncs to the Mama Put API — its application programming interface, the service the till talks to — when the connection comes back. Every framework builds it in the same order; here, with each platform's own tools.

The lessons, in order:

- **Getting set up, then the first window:** installing and setting up on each platform; your first native app and how each platform draws the screen and answers a click; windows and layout; input and shortcuts; menus and the tray; structuring the app.
- **The till's insides:** state and data flow; each platform's split and messages across it; local data; settings and files; talking to the Mama Put service; offline orders, conflicts and retries.
- **The counter:** taking orders, payments, printing receipts, the live kitchen screen, notifications.
- **Quality:** accessibility, themes and high-density screens, security, testing the logic and through the real windows, performance and size, logs and crash reports.
- **Shipping:** packaging and installers, code signing, safe self-updating, automated builds for every platform.

## Check your understanding
<!-- bite: 2cafce94-17d8-4056-882d-955b27b74017 -->

Try each one before you open the answer.

1. <!-- q: mcq id="a0066113" -->
   An app must run on several operating systems, but repeating everything per platform is too costly. Which compromise does native development use?

   - [x] A shared core for the logic, with a native interface per platform
   - [ ] One interface drawn identically everywhere, with no platform conventions
   - [ ] Giving up on all but one platform no matter who the users are

   <details><summary>Answer</summary>

   A shared core with a native interface per platform. The boundary sits at the interface, where platforms differ; everything below is shared.

   </details>

2. <!-- q: open id="8d7786bb" -->
   In your own words, what will you build across this subject, and what is it for?

   <details><summary>Answer</summary>

   Mama Put Till, the counter app for a roadside food seller: it takes orders with no internet, prints receipts, shows the kitchen new orders live, and syncs to the Mama Put API when the connection returns. Here it is built with each platform's own tools.

   </details>

3. <!-- q: gap id="10a56688" answers="interface" -->
   With native tools the cost is linear in platforms, because each extra platform means another ___ to build, test and maintain.

   <details><summary>Answer</summary>

   Interface. Three platforms means three interfaces, pipelines, bug sets and expertise areas — unless the logic below is shared.

   </details>

## Before moving on
<!-- bite: 4803feda-b6c4-43ce-9b86-f4173726ec09 -->

**Done when** you can summarise this subject in your own words: what native development is for, the route from setting up to shipping, and the Mama Put Till app you will build — and you know what [[desktop/frameworks/native/01-installing-and-setting-up-native|lesson 01]] will ask you to ready for the platforms you target.

**Next:** [[desktop/frameworks/native/01-installing-and-setting-up-native|01 — Installing and Setting Up Xcode and Visual Studio]] gets the tools working, platform by platform. That lesson is still a planned stub.

## Related
<!-- bite: 1c019296-79b4-43ad-bd62-51aeb5e4a63b -->

- [[desktop/frameworks/index|All desktop frameworks]] · [[desktop/frameworks/native/index|Native subject index]]
- [[desktop/frameworks/native/01-installing-and-setting-up-native|01 — Installing and Setting Up Xcode and Visual Studio]]
- [[desktop/index|Desktop]]: the core ideas this subject builds on

## About this lesson
<!-- bite: ddee9d66-17fa-406b-8ef3-4b2b6add8ff4 -->

**Level:** intermediate to advanced. **Covers:** what native development is, why it exists, and the route through this subject only. **Sources:** the [[desktop/frameworks/native/index|Native subject index]] for the definition and lesson route, its source line citing Apple, Microsoft and `GNOME` documentation, and the planned 01 stub. Most route lessons are still stubs.
