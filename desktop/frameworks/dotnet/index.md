# .NET (C# Desktop)

**.NET desktop development builds apps in C# and XAML; it is the default in Windows-heavy and enterprise environments.**

## The options, and they are confusingly many

| | Targets | Status |
|---|---|---|
| **WinUI 3** | Windows only | Microsoft's current Windows recommendation |
| **WPF** | Windows only | Old, stable, enormous existing codebase |
| **WinForms** | Windows only | Older still; alive for internal tools |
| **.NET MAUI** | Win, macOS, iOS, Android | Microsoft's cross-platform bet |
| **Avalonia** | Win, macOS, **Linux**, mobile, web | **Third-party, and often the better choice** |

**Avalonia is the one to know about.** It's community-driven, WPF-like, genuinely cross-platform including Linux (which MAUI does not target), and it draws its own controls so rendering is identical everywhere — with the accessibility caveat that implies → [[desktop/frameworks/index|frameworks/]].

## The things to know

**XAML plus MVVM is the model** — declarative markup, data binding, and a ViewModel holding presentation state. **Data binding is the central idea**, and it's the same concept React reinvented differently: the UI is a function of state, and you mutate state rather than widgets.

**C# is a genuinely good language** — mature generics, LINQ, async/await (which it popularised before JavaScript), strong tooling. Closest neighbour in this vault is [[languages/01-java/index|Java]].

**Single-file publish and AOT compilation** produce self-contained executables without a runtime install — a large improvement over the historical ".NET Framework version" pain.

**The honest constraint: this is a Windows-first ecosystem.** Cross-platform works, but the documentation, samples and hiring market assume Windows. **If your users are on Windows, this is the strongest option available**; if they aren't, weigh Avalonia or something else.

## What you'll build

**Mama Put Till**, the counter app for the roadside food seller from [[backend/frameworks/index|the backend frameworks]]: it takes orders with no internet, prints receipts, shows the kitchen new orders live, and syncs to the Mama Put API when the connection comes back. Every desktop framework builds it in the same order, so they compare.

## Lessons

### Getting set up

- [[desktop/frameworks/dotnet/00-introduction|00 — Introduction to .NET]]: what this subject is about and what you will be learning in it.
- [[desktop/frameworks/dotnet/01-installing-and-setting-up-dotnet|01 — Installing and Setting Up .NET]]: the language and tools .NET needs, an editor, and the `mama-put-till` project, with a check that an empty window opens. *Coming soon.*

### Part 1: the first window

- [[desktop/frameworks/dotnet/02-your-first-dotnet-app|02 — Your First .NET App]]: what .NET is, how it draws the screen, and following one click from the mouse to the code and back. *Coming soon.*
- [[desktop/frameworks/dotnet/03-windows-and-layout|03 — Windows and Layout]]: the till's main window, a layout that fits a small counter screen, and remembering the window's size. *Coming soon.*
- [[desktop/frameworks/dotnet/04-input-focus-and-shortcuts|04 — Input, Focus and Shortcuts]]: a keyboard-first till: focus, tab order and shortcuts for the busy lunch hour. *Coming soon.*
- [[desktop/frameworks/dotnet/05-menus-and-the-tray|05 — Menus and the Tray]]: the till's menus on each platform, and a tray icon that shows when orders are waiting to sync. *Coming soon.*
- [[desktop/frameworks/dotnet/06-structuring-the-app|06 — Structuring the App]]: where the UI, the logic and the data each live, and keeping them apart so they can be tested. *Coming soon.*

### Part 2: the till's insides

- [[desktop/frameworks/dotnet/07-state-and-data-flow|07 — State and Data Flow]]: the current order, the menu and the queue as state, and one way for changes to reach the screen. *Coming soon.*
- [[desktop/frameworks/dotnet/08-processes-threads-and-ipc|08 — Processes, Threads and IPC]]: how .NET splits the app, sending messages across the split, and slow work off the UI thread. *Coming soon.*
- [[desktop/frameworks/dotnet/09-local-data-with-sqlite|09 — Local Data with SQLite]]: the till's own database, migrations on the counter's machine, and today's orders kept safe. *Coming soon.*
- [[desktop/frameworks/dotnet/10-settings-and-files|10 — Settings and Files]]: the till's settings, the right folders on each platform, and the logs. *Coming soon.*
- [[desktop/frameworks/dotnet/11-talking-to-the-mama-put-api|11 — Talking to the Mama Put API]]: logging in the cashier, calling the Mama Put API, and keeping the token in the system's keychain. *Coming soon.*
- [[desktop/frameworks/dotnet/12-offline-orders-1|12 — Offline Orders 1: The Queue]]: taking orders with no internet, a queue saved to disk, and sending it when the connection returns. *Coming soon.*
- [[desktop/frameworks/dotnet/13-offline-orders-2|13 — Offline Orders 2: Conflicts and Retries]]: idempotency keys so nothing is sent twice, a dish that sold out while offline, and showing the cashier what failed. *Coming soon.*

### Part 3: the counter

- [[desktop/frameworks/dotnet/14-taking-an-order|14 — Taking an Order]]: the order screen: picking dishes, changing quantities, and totals in naira. *Coming soon.*
- [[desktop/frameworks/dotnet/15-payments-at-the-counter|15 — Payments at the Counter]]: cash, transfer and card, and marking an order paid through the Mama Put API. *Coming soon.*
- [[desktop/frameworks/dotnet/16-printing-receipts|16 — Printing Receipts]]: a receipt layout, the print dialog, and printing straight to a receipt printer. *Coming soon.*
- [[desktop/frameworks/dotnet/17-the-kitchen-screen-live|17 — The Kitchen Screen, Live]]: a second window for the kitchen that shows new orders as they arrive. *Coming soon.*
- [[desktop/frameworks/dotnet/18-notifications|18 — Notifications]]: telling the cashier when an online order comes in or a sync fails, without getting in the way. *Coming soon.*

### Part 4: quality

- [[desktop/frameworks/dotnet/19-accessibility|19 — Accessibility]]: the till with a screen reader and with only a keyboard, contrast, and text size. *Coming soon.*
- [[desktop/frameworks/dotnet/20-themes-dark-mode-and-high-dpi|20 — Themes, Dark Mode and High-DPI]]: light and dark mode, sharp drawing on any screen, and the kitchen window on a second monitor. *Coming soon.*
- [[desktop/frameworks/dotnet/21-security|21 — Security]]: what the till must never trust, safe content in the window, and keeping secrets in the keychain. *Coming soon.*
- [[desktop/frameworks/dotnet/22-testing-1|22 — Testing 1: The Logic]]: unit tests for totals, the queue and syncing, with no window open. *Coming soon.*
- [[desktop/frameworks/dotnet/23-testing-2|23 — Testing 2: Clicking Through the Real App]]: tests that drive the real windows, and running them on every platform. *Coming soon.*
- [[desktop/frameworks/dotnet/24-performance-and-size|24 — Performance and Size]]: how fast the till starts, how much memory it uses, and how big the download is. *Coming soon.*
- [[desktop/frameworks/dotnet/25-logs-and-crash-reports|25 — Logs and Crash Reports]]: logs the owner can send you, and crash reports with permission. *Coming soon.*

### Part 5: shipping

- [[desktop/frameworks/dotnet/26-packaging-and-installers|26 — Packaging and Installers]]: installers for Windows, macOS and Linux. *Coming soon.*
- [[desktop/frameworks/dotnet/27-code-signing|27 — Code Signing]]: signing the till for Windows and macOS, and notarisation. *Coming soon.*
- [[desktop/frameworks/dotnet/28-auto-update|28 — Auto-Update]]: the till updating itself safely, and rolling back a bad version. *Coming soon.*
- [[desktop/frameworks/dotnet/29-ci-builds-for-every-platform|29 — CI Builds for Every Platform]]: one pipeline that builds, signs and releases the till for all three systems. *Coming soon.*

## Related
- [[desktop/frameworks/index|Desktop frameworks]] · [[languages/01-java/index|Java]] (nearest neighbour here)

## About this subject

- **Level:** intermediate.
- **Sources:** Microsoft and Avalonia documentation.
- **Not covered yet:** lessons 01–29 are still Coming soon.
