# Native (Each Platform's Own Tools)

**Native desktop development is writing the app once per operating system, with that system's own SDK: the best result, and the most work.**

## The stacks

| Platform | UI | Language |
|---|---|---|
| **macOS** | SwiftUI (modern) / AppKit (mature) | **Swift** |
| **Windows** | WinUI 3 / WPF | **C#** |
| **Linux** | GTK4 / libadwaita, or Qt | C, Rust, Python, C++ |

## When this is right

**When the app *is* the platform experience.** Professional creative tools, system utilities, anything where users are expert and notice everything. Apple's own apps, Windows system tools.

**When you need APIs nobody wraps** — deep OS integration, a specific hardware framework, kernel-adjacent behaviour, a new platform feature on day one.

**When performance or size is genuinely critical.** A native app can be a few MB with near-zero idle memory.

**When you only ship to one platform.** If your users are all on macOS, "cross-platform" is a cost with no benefit — and SwiftUI is a genuinely pleasant way to build.

## The things to know

**The cost is linear in platforms and it is not amortised.** Three platforms is three UIs, three build pipelines, three sets of bugs, three areas of expertise. **The usual compromise is a shared core** — business logic in Rust, C++ or Kotlin Multiplatform — **with a native UI per platform.** That's the architecture behind several well-regarded cross-platform apps, and it's a straightforward application of [[systems-engineering/07-architecture-and-interfaces|interface design]]: put the boundary where the platforms genuinely differ, which is the UI, and share everything below it.

**SwiftUI and WinUI have converged on the same model** — declarative UI as a function of state, with the framework diffing. The same idea as React → [[frontend/frameworks/react/index|React]]. **Learning one makes the others much faster.**

**Accessibility, localisation and platform conventions come free**, which is the quiet argument for native and the thing cross-platform toolkits spend the most effort approximating.

## What you'll build

**Mama Put Till**, the counter app for the roadside food seller from [[backend/frameworks/index|the backend frameworks]]: it takes orders with no internet, prints receipts, shows the kitchen new orders live, and syncs to the Mama Put API when the connection comes back. Every desktop framework builds it in the same order, so they compare.

## Lessons

### Getting set up

- [[desktop/frameworks/native/00-introduction|00 — Introduction to Native]]: what this subject is about and what you will be learning in it.
- [[desktop/frameworks/native/01-installing-and-setting-up-native|01 — Installing and Setting Up Xcode and Visual Studio]]: Xcode for SwiftUI and AppKit on the Mac, Visual Studio for WinUI on Windows, and the `mama-put-till` project on each, with a check that an empty window opens. *Coming soon.*

### Part 1: the first window

- [[desktop/frameworks/native/02-your-first-native-app|02 — Your First Native App]]: what each platform's own tools are, how they draw the screen, and following one click from the mouse to the code and back. *Coming soon.*
- [[desktop/frameworks/native/03-windows-and-layout|03 — Windows and Layout]]: the till's main window, a layout that fits a small counter screen, and remembering the window's size. *Coming soon.*
- [[desktop/frameworks/native/04-input-focus-and-shortcuts|04 — Input, Focus and Shortcuts]]: a keyboard-first till: focus, tab order and shortcuts for the busy lunch hour. *Coming soon.*
- [[desktop/frameworks/native/05-menus-and-the-tray|05 — Menus and the Tray]]: the till's menus on each platform, and a tray icon that shows when orders are waiting to sync. *Coming soon.*
- [[desktop/frameworks/native/06-structuring-the-app|06 — Structuring the App]]: where the UI, the logic and the data each live, and keeping them apart so they can be tested. *Coming soon.*

### Part 2: the till's insides

- [[desktop/frameworks/native/07-state-and-data-flow|07 — State and Data Flow]]: the current order, the menu and the queue as state, and one way for changes to reach the screen. *Coming soon.*
- [[desktop/frameworks/native/08-processes-threads-and-ipc|08 — Processes, Threads and IPC]]: how each platform splits the app, sending messages across the split, and slow work off the UI thread. *Coming soon.*
- [[desktop/frameworks/native/09-local-data-with-sqlite|09 — Local Data with SQLite]]: the till's own database, migrations on the counter's machine, and today's orders kept safe. *Coming soon.*
- [[desktop/frameworks/native/10-settings-and-files|10 — Settings and Files]]: the till's settings, the right folders on each platform, and the logs. *Coming soon.*
- [[desktop/frameworks/native/11-talking-to-the-mama-put-api|11 — Talking to the Mama Put API]]: logging in the cashier, calling the Mama Put API, and keeping the token in the system's keychain. *Coming soon.*
- [[desktop/frameworks/native/12-offline-orders-1|12 — Offline Orders 1: The Queue]]: taking orders with no internet, a queue saved to disk, and sending it when the connection returns. *Coming soon.*
- [[desktop/frameworks/native/13-offline-orders-2|13 — Offline Orders 2: Conflicts and Retries]]: idempotency keys so nothing is sent twice, a dish that sold out while offline, and showing the cashier what failed. *Coming soon.*

### Part 3: the counter

- [[desktop/frameworks/native/14-taking-an-order|14 — Taking an Order]]: the order screen: picking dishes, changing quantities, and totals in naira. *Coming soon.*
- [[desktop/frameworks/native/15-payments-at-the-counter|15 — Payments at the Counter]]: cash, transfer and card, and marking an order paid through the Mama Put API. *Coming soon.*
- [[desktop/frameworks/native/16-printing-receipts|16 — Printing Receipts]]: a receipt layout, the print dialog, and printing straight to a receipt printer. *Coming soon.*
- [[desktop/frameworks/native/17-the-kitchen-screen-live|17 — The Kitchen Screen, Live]]: a second window for the kitchen that shows new orders as they arrive. *Coming soon.*
- [[desktop/frameworks/native/18-notifications|18 — Notifications]]: telling the cashier when an online order comes in or a sync fails, without getting in the way. *Coming soon.*

### Part 4: quality

- [[desktop/frameworks/native/19-accessibility|19 — Accessibility]]: the till with a screen reader and with only a keyboard, contrast, and text size. *Coming soon.*
- [[desktop/frameworks/native/20-themes-dark-mode-and-high-dpi|20 — Themes, Dark Mode and High-DPI]]: light and dark mode, sharp drawing on any screen, and the kitchen window on a second monitor. *Coming soon.*
- [[desktop/frameworks/native/21-security|21 — Security]]: what the till must never trust, safe content in the window, and keeping secrets in the keychain. *Coming soon.*
- [[desktop/frameworks/native/22-testing-1|22 — Testing 1: The Logic]]: unit tests for totals, the queue and syncing, with no window open. *Coming soon.*
- [[desktop/frameworks/native/23-testing-2|23 — Testing 2: Clicking Through the Real App]]: tests that drive the real windows, and running them on every platform. *Coming soon.*
- [[desktop/frameworks/native/24-performance-and-size|24 — Performance and Size]]: how fast the till starts, how much memory it uses, and how big the download is. *Coming soon.*
- [[desktop/frameworks/native/25-logs-and-crash-reports|25 — Logs and Crash Reports]]: logs the owner can send you, and crash reports with permission. *Coming soon.*

### Part 5: shipping

- [[desktop/frameworks/native/26-packaging-and-installers|26 — Packaging and Installers]]: installers for Windows, macOS and Linux. *Coming soon.*
- [[desktop/frameworks/native/27-code-signing|27 — Code Signing]]: signing the till for Windows and macOS, and notarisation. *Coming soon.*
- [[desktop/frameworks/native/28-auto-update|28 — Auto-Update]]: the till updating itself safely, and rolling back a bad version. *Coming soon.*
- [[desktop/frameworks/native/29-ci-builds-for-every-platform|29 — CI Builds for Every Platform]]: one pipeline that builds, signs and releases the till for all three systems. *Coming soon.*

## Related
- [[desktop/frameworks/index|Desktop frameworks]] · [[desktop/01-what-desktop-development-is|What Desktop Development Is]]

## About this subject

- **Level:** intermediate to advanced.
- **Sources:** Apple, Microsoft and GNOME documentation.
- **Not covered yet:** lessons 01–29 are still Coming soon.
