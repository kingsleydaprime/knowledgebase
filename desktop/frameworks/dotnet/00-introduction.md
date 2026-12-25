---
id: a7ec7972-1d8d-4110-997b-2edcbe957fa1
---

# Introduction to .NET

**.NET is a family of tools for building desktop apps in C#, where the interface is described in markup and data binding keeps the screen in step with the app's state.**

## Before you start
<!-- bite: 155fc871-d010-4b8e-9701-7342642f30d2 -->

The ideas behind every desktop framework are taught once in the core material: start with [[desktop/index|Desktop]] for what a desktop app is and how it differs from a website. The next lesson, 01 — Installing and Setting Up .NET, is planned around the language and tools .NET needs, an editor, and the `mama-put-till` project, with a check that an empty window opens.

This is intermediate work in C# with declarative markup — `XAML` plus a view-model pattern.

By the end of this lesson you can:

- say what .NET is for, in your own words;
- name the route through this subject, from setting up to shipping;
- say what you will build: Mama Put Till, the counter app for a roadside food seller;
- know what to ready before [[desktop/frameworks/dotnet/01-installing-and-setting-up-dotnet|lesson 01]]: core reading, language, tools and editor.

## What .NET is
<!-- bite: 7c400c86-10af-4426-8249-1604eba22b6a -->

.NET sits on the desktop core: a display part and a logic part on the user's computer. This subject is one way of building both, in C#, with the platform's own controls doing the drawing.

It exists because a desktop app needs more than a window. The model is plain: declarative markup, data binding, and a view-model holding presentation state. Binding is central — the interface is a function of state, so you change state rather than wrestling with widgets. Ahead-of-time compilation and single-file publishing can produce self-contained programs without a separate runtime install.

When is it right among the frameworks? It is the default in Windows-heavy and enterprise settings, strongest if your users are on Windows. The honest constraint: a Windows-first ecosystem whose documentation, samples and hiring market assume Windows. Cross-platform work is possible, and the main route is third-party Avalonia — community-driven, able to target Linux, drawing its own controls so rendering is identical everywhere, with the accessibility caveat that implies. If your users are not mainly on Windows, weigh that caveat.

## Think of it like this
<!-- bite: 2a0e9d00-3590-4898-9b3e-1d4c5667a69f -->

Think of the till screen as a printed price list tied by string to the order pad behind the counter. The list shows which labels exist and where they sit; the pad holds the current total. Write a new total on the pad and the label changes to match, without repainting the list each time.

That string is data binding: markup describes the screen, bindings tie it to state, and changing state changes what shows.

**Where the analogy stops working.** String does not decide what to write on the pad. Binding keeps screen and state in step; ordering rules, the offline queue and the receipt layout still have to be designed in later lessons.

## The key ideas, before you start
<!-- bite: 64406db8-8cc9-4068-8880-82c868bc9fa5 -->

Five ideas carry the whole subject. You don't need to remember them yet; each one gets its own lesson, named in brackets.

1. **The screen is described in markup.** You write XAML that says which controls exist and where they sit, instead of building them one by one in code ([[desktop/frameworks/dotnet/02-your-first-dotnet-app|lesson 02]] and [[desktop/frameworks/dotnet/03-windows-and-layout|lesson 03]]).
2. **Binding keeps the screen in step with the data.** Change the order total and the label showing it changes by itself ([[desktop/frameworks/dotnet/07-state-and-data-flow|lesson 07]]).
3. **A view-model holds what the screen shows.** It sits between the screen and the till's logic, so you can test it without opening a window ([[desktop/frameworks/dotnet/06-structuring-the-app|lesson 06]] and [[desktop/frameworks/dotnet/22-testing-1|lesson 22]]).
4. **Windows first, other platforms through Avalonia.** The tools and samples assume Windows, and Avalonia is the main route to the Mac and Linux ([[desktop/frameworks/dotnet/01-installing-and-setting-up-dotnet|lesson 01]] and [[desktop/frameworks/dotnet/29-ci-builds-for-every-platform|lesson 29]]).
5. **It can ship as one self-contained program.** The app can be published with everything it needs inside, so the seller installs no separate runtime ([[desktop/frameworks/dotnet/26-packaging-and-installers|lesson 26]]).

## What you'll learn in this subject
<!-- bite: e9f786a1-0ada-40da-9367-1023b3c5131b -->

This subject builds one real app from the first lesson to the last: **Mama Put Till**, the counter app for the roadside food seller whose backend the backend frameworks build. It takes orders with no internet, prints receipts, shows the kitchen new orders live, and syncs to the Mama Put API — its application programming interface, the service the till talks to — when the connection comes back. Every desktop framework builds it in the same order, so they compare.

The lessons, in order:

- **Getting set up, then the first window:** installing and setting up; your first .NET app and one click's journey from mouse to code; windows and layout; input and shortcuts; menus and the tray; structuring the app.
- **The till's insides:** state and data flow; the app's split and messages across it; local data; settings and files; talking to the Mama Put service; offline orders, conflicts and retries.
- **The counter:** taking orders, payments, printing receipts, the live kitchen screen, notifications.
- **Quality:** accessibility, themes and high-density screens, security, testing the logic and through the real windows, performance and size, logs and crash reports.
- **Shipping:** packaging and installers, code signing, safe self-updating, automated builds for every platform.

Most of those lessons are still coming soon.

## Check your understanding
<!-- bite: f536492f-e41f-4416-b3f8-76375742604f -->

Try each one before you open the answer.

1. <!-- q: mcq id="e3459ee7" -->
   A desktop approach describes its screen in markup and ties the screen to state with data binding, so the interface is a function of that state. When the state changes, what mainly happens?

   - [x] The screen updates because it follows the state
   - [ ] The business rules rewrite themselves
   - [ ] The app automatically becomes cross-platform

   <details><summary>Answer</summary>

   The screen updates because it follows the state. Binding is the tie between them: you change the state, and the labels that depend on it change to match.

   </details>

2. <!-- q: open id="313cdd17" -->
   In your own words, what will you build across this subject, and what is it for?

   <details><summary>Answer</summary>

   Mama Put Till, the counter app for a roadside food seller: it takes orders with no internet, prints receipts, shows the kitchen new orders live, and syncs to the Mama Put API when the connection returns.

   </details>

3. <!-- q: gap id="606ca53d" answers="Windows" -->
   .NET is a Windows-first ecosystem, so it is the strongest choice when your users are mainly on ___.

   <details><summary>Answer</summary>

   Windows. The honest constraint is that documentation, samples and the hiring market assume Windows, even though cross-platform options exist.

   </details>

## Before moving on
<!-- bite: 895acc11-43f6-4ebe-acc5-555970c3ddd3 -->

**Done when** you can summarise this subject in your own words: what .NET is for, the route from setting up to shipping, and the Mama Put Till app you will build — and you know what [[desktop/frameworks/dotnet/01-installing-and-setting-up-dotnet|lesson 01]] will ask you to ready.

**Next:** [[desktop/frameworks/dotnet/01-installing-and-setting-up-dotnet|01 — Installing and Setting Up .NET]] gets the tool working. That lesson is still a stub, so expect a planned lesson there rather than a written one.

## Related
<!-- bite: 84c66938-ee39-4717-9a99-3e36b4e09c53 -->

- [[desktop/frameworks/index|All desktop frameworks]] · [[desktop/frameworks/dotnet/index|.NET subject index]]
- [[desktop/frameworks/dotnet/01-installing-and-setting-up-dotnet|01 — Installing and Setting Up .NET]]
- [[desktop/index|Desktop]]: the core ideas this subject builds on

## About this lesson
<!-- bite: 9511595e-dc8e-4765-87c1-66153f29b1e6 -->

**Level:** intermediate. **Covers:** what .NET is, why it exists, and the route through this subject only. **Sources:** the [[desktop/frameworks/dotnet/index|.NET subject index]] for the definition and lesson route, its source line citing Microsoft and Avalonia documentation, and the planned 01 stub for what to ready before it. Most lessons on that route are still stubs.
