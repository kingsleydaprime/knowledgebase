# Tauri (Rust Desktop)

**Tauri builds desktop apps with a Rust backend and a web frontend drawn by the operating system's own webview.**

It is the current recommendation for new desktop work by a web developer.

## The shape

```text
your web frontend (React/Svelte/vanilla — any of them)
        ↕  invoke()  /  events
Rust backend  — #[tauri::command] functions
        ↕
OS webview: WebKit (macOS) · WebView2 (Windows) · WebKitGTK (Linux)
```

```rust
#[tauri::command]
fn read_config(path: String) -> Result<String, String> {
    std::fs::read_to_string(path).map_err(|e| e.to_string())
}
```
```js
const cfg = await invoke("read_config", { path: "app.toml" });
```

## The things to know

**Binaries are ~5–15 MB**, against Electron's 120–200 — because the webview is already on the machine.

**Security is allowlist-based by design.** The frontend can call *only* the commands you expose. This is stronger than Electron's `contextIsolation`, which is opt-in and frequently misconfigured.

**The real cost: three webview engines.** You've swapped "bundle one browser" for "test against three", and WebKitGTK on Linux is the weakest of them. **This is the browser-compatibility problem you thought you'd left behind** — and it's the honest counterweight to the size argument.

**You need some Rust** → [[languages/03-rust/index|Rust]]. Not deep Rust — commands, `Result`, serde — but the learning curve is real if you've only written TypeScript.

**v2 (2024) added mobile targets** (iOS/Android), which changes the calculus if you want one codebase across desktop and mobile.

## What you'll build

**Mama Put Till**, the counter app for the roadside food seller from [[backend/frameworks/index|the backend frameworks]]: it takes orders with no internet, prints receipts, shows the kitchen new orders live, and syncs to the Mama Put API when the connection comes back. Every desktop framework builds it in the same order, so they compare.

## Lessons

### Getting set up

- [[desktop/frameworks/tauri/00-introduction|00 — Introduction to Tauri]]: what this subject is about and what you will be learning in it.
- [[desktop/frameworks/tauri/01-installing-and-setting-up-tauri|01 — Installing and Setting Up Tauri]]: the language and tools Tauri needs, an editor, and the `mama-put-till` project, with a check that an empty window opens. *Coming soon.*

### Part 1: the first window

- [[desktop/frameworks/tauri/02-your-first-tauri-app|02 — Your First Tauri App]]: what Tauri is, how it draws the screen, and following one click from the mouse to the code and back. *Coming soon.*
- [[desktop/frameworks/tauri/03-windows-and-layout|03 — Windows and Layout]]: the till's main window, a layout that fits a small counter screen, and remembering the window's size. *Coming soon.*
- [[desktop/frameworks/tauri/04-input-focus-and-shortcuts|04 — Input, Focus and Shortcuts]]: a keyboard-first till: focus, tab order and shortcuts for the busy lunch hour. *Coming soon.*
- [[desktop/frameworks/tauri/05-menus-and-the-tray|05 — Menus and the Tray]]: the till's menus on each platform, and a tray icon that shows when orders are waiting to sync. *Coming soon.*
- [[desktop/frameworks/tauri/06-structuring-the-app|06 — Structuring the App]]: where the UI, the logic and the data each live, and keeping them apart so they can be tested. *Coming soon.*

### Part 2: the till's insides

- [[desktop/frameworks/tauri/07-state-and-data-flow|07 — State and Data Flow]]: the current order, the menu and the queue as state, and one way for changes to reach the screen. *Coming soon.*
- [[desktop/frameworks/tauri/08-processes-threads-and-ipc|08 — Processes, Threads and IPC]]: how Tauri splits the app, sending messages across the split, and slow work off the UI thread. *Coming soon.*
- [[desktop/frameworks/tauri/09-local-data-with-sqlite|09 — Local Data with SQLite]]: the till's own database, migrations on the counter's machine, and today's orders kept safe. *Coming soon.*
- [[desktop/frameworks/tauri/10-settings-and-files|10 — Settings and Files]]: the till's settings, the right folders on each platform, and the logs. *Coming soon.*
- [[desktop/frameworks/tauri/11-talking-to-the-mama-put-api|11 — Talking to the Mama Put API]]: logging in the cashier, calling the Mama Put API, and keeping the token in the system's keychain. *Coming soon.*
- [[desktop/frameworks/tauri/12-offline-orders-1|12 — Offline Orders 1: The Queue]]: taking orders with no internet, a queue saved to disk, and sending it when the connection returns. *Coming soon.*
- [[desktop/frameworks/tauri/13-offline-orders-2|13 — Offline Orders 2: Conflicts and Retries]]: idempotency keys so nothing is sent twice, a dish that sold out while offline, and showing the cashier what failed. *Coming soon.*

### Part 3: the counter

- [[desktop/frameworks/tauri/14-taking-an-order|14 — Taking an Order]]: the order screen: picking dishes, changing quantities, and totals in naira. *Coming soon.*
- [[desktop/frameworks/tauri/15-payments-at-the-counter|15 — Payments at the Counter]]: cash, transfer and card, and marking an order paid through the Mama Put API. *Coming soon.*
- [[desktop/frameworks/tauri/16-printing-receipts|16 — Printing Receipts]]: a receipt layout, the print dialog, and printing straight to a receipt printer. *Coming soon.*
- [[desktop/frameworks/tauri/17-the-kitchen-screen-live|17 — The Kitchen Screen, Live]]: a second window for the kitchen that shows new orders as they arrive. *Coming soon.*
- [[desktop/frameworks/tauri/18-notifications|18 — Notifications]]: telling the cashier when an online order comes in or a sync fails, without getting in the way. *Coming soon.*

### Part 4: quality

- [[desktop/frameworks/tauri/19-accessibility|19 — Accessibility]]: the till with a screen reader and with only a keyboard, contrast, and text size. *Coming soon.*
- [[desktop/frameworks/tauri/20-themes-dark-mode-and-high-dpi|20 — Themes, Dark Mode and High-DPI]]: light and dark mode, sharp drawing on any screen, and the kitchen window on a second monitor. *Coming soon.*
- [[desktop/frameworks/tauri/21-security|21 — Security]]: what the till must never trust, safe content in the window, and keeping secrets in the keychain. *Coming soon.*
- [[desktop/frameworks/tauri/22-testing-1|22 — Testing 1: The Logic]]: unit tests for totals, the queue and syncing, with no window open. *Coming soon.*
- [[desktop/frameworks/tauri/23-testing-2|23 — Testing 2: Clicking Through the Real App]]: tests that drive the real windows, and running them on every platform. *Coming soon.*
- [[desktop/frameworks/tauri/24-performance-and-size|24 — Performance and Size]]: how fast the till starts, how much memory it uses, and how big the download is. *Coming soon.*
- [[desktop/frameworks/tauri/25-logs-and-crash-reports|25 — Logs and Crash Reports]]: logs the owner can send you, and crash reports with permission. *Coming soon.*

### Part 5: shipping

- [[desktop/frameworks/tauri/26-packaging-and-installers|26 — Packaging and Installers]]: installers for Windows, macOS and Linux. *Coming soon.*
- [[desktop/frameworks/tauri/27-code-signing|27 — Code Signing]]: signing the till for Windows and macOS, and notarisation. *Coming soon.*
- [[desktop/frameworks/tauri/28-auto-update|28 — Auto-Update]]: the till updating itself safely, and rolling back a bad version. *Coming soon.*
- [[desktop/frameworks/tauri/29-ci-builds-for-every-platform|29 — CI Builds for Every Platform]]: one pipeline that builds, signs and releases the till for all three systems. *Coming soon.*

## Related
- [[desktop/frameworks/electron/index|Electron]] — the incumbent it targets
- [[desktop/frameworks/index|Desktop frameworks]] · [[languages/03-rust/index|Rust]]

## About this subject

- **Level:** intermediate.
- **Sources:** the Tauri documentation.
- **Not covered yet:** lessons 01–29 are still Coming soon.
