# Electron (JavaScript Desktop)

**Electron builds desktop apps from web code by bundling Chromium and Node into every app.**

It is the incumbent: VS Code, Slack, Discord, Obsidian, Postman and Figma desktop all use it.

## The shape

**Main process** (Node) — one per app. Owns windows, menus, the filesystem, native APIs.
**Renderer process** (Chromium) — one per window. Your web UI. **Should have no direct Node access.**
**Preload script** — the bridge, exposing a narrow, explicit API to the renderer.

```js
// preload.js — the ONLY thing the renderer should see
contextBridge.exposeInMainWorld("api", {
  readConfig: (p) => ipcRenderer.invoke("read-config", p),
});
```

## The things to know

**Security is opt-in and this is where apps get compromised.** Set `nodeIntegration: false`, `contextIsolation: true`, `sandbox: true`, and expose a deliberate API through a preload script. **A renderer with Node access plus any XSS is arbitrary code execution on the user's machine** → [[cybersecurity/04-web-security/index|web security]].

**Memory and size are the standing criticism** — a whole Chromium per app. Legitimate, and empirically survivable: the most-used editor in the world ships this way.

**The ecosystem is the real advantage.** Any npm package, mature tooling (electron-builder, electron-updater), enormous prior art for every problem you'll hit, and auto-update that works.

**Chromium is consistent everywhere**, which is Electron's genuine technical win over Tauri: one renderer, one set of bugs, no per-platform CSS surprises.

**Keep Chromium updated.** You are shipping a browser; its CVEs are now your CVEs → [[devops/12-sre-and-platform-engineering/04-devsecops|DevSecOps]].

## What you'll build

**Mama Put Till**, the counter app for the roadside food seller from [[backend/frameworks/index|the backend frameworks]]: it takes orders with no internet, prints receipts, shows the kitchen new orders live, and syncs to the Mama Put API when the connection comes back. Every desktop framework builds it in the same order, so they compare.

## Lessons

### Getting set up

- [[desktop/frameworks/electron/00-introduction|00 — Introduction to Electron]]: what this subject is about and what you will be learning in it.
- [[desktop/frameworks/electron/01-installing-and-setting-up-electron|01 — Installing and Setting Up Electron]]: the language and tools Electron needs, an editor, and the `mama-put-till` project, with a check that an empty window opens. *Coming soon.*

### Part 1: the first window

- [[desktop/frameworks/electron/02-your-first-electron-app|02 — Your First Electron App]]: what Electron is, how it draws the screen, and following one click from the mouse to the code and back. *Coming soon.*
- [[desktop/frameworks/electron/03-windows-and-layout|03 — Windows and Layout]]: the till's main window, a layout that fits a small counter screen, and remembering the window's size. *Coming soon.*
- [[desktop/frameworks/electron/04-input-focus-and-shortcuts|04 — Input, Focus and Shortcuts]]: a keyboard-first till: focus, tab order and shortcuts for the busy lunch hour. *Coming soon.*
- [[desktop/frameworks/electron/05-menus-and-the-tray|05 — Menus and the Tray]]: the till's menus on each platform, and a tray icon that shows when orders are waiting to sync. *Coming soon.*
- [[desktop/frameworks/electron/06-structuring-the-app|06 — Structuring the App]]: where the UI, the logic and the data each live, and keeping them apart so they can be tested. *Coming soon.*

### Part 2: the till's insides

- [[desktop/frameworks/electron/07-state-and-data-flow|07 — State and Data Flow]]: the current order, the menu and the queue as state, and one way for changes to reach the screen. *Coming soon.*
- [[desktop/frameworks/electron/08-processes-threads-and-ipc|08 — Processes, Threads and IPC]]: how Electron splits the app, sending messages across the split, and slow work off the UI thread. *Coming soon.*
- [[desktop/frameworks/electron/09-local-data-with-sqlite|09 — Local Data with SQLite]]: the till's own database, migrations on the counter's machine, and today's orders kept safe. *Coming soon.*
- [[desktop/frameworks/electron/10-settings-and-files|10 — Settings and Files]]: the till's settings, the right folders on each platform, and the logs. *Coming soon.*
- [[desktop/frameworks/electron/11-talking-to-the-mama-put-api|11 — Talking to the Mama Put API]]: logging in the cashier, calling the Mama Put API, and keeping the token in the system's keychain. *Coming soon.*
- [[desktop/frameworks/electron/12-offline-orders-1|12 — Offline Orders 1: The Queue]]: taking orders with no internet, a queue saved to disk, and sending it when the connection returns. *Coming soon.*
- [[desktop/frameworks/electron/13-offline-orders-2|13 — Offline Orders 2: Conflicts and Retries]]: idempotency keys so nothing is sent twice, a dish that sold out while offline, and showing the cashier what failed. *Coming soon.*

### Part 3: the counter

- [[desktop/frameworks/electron/14-taking-an-order|14 — Taking an Order]]: the order screen: picking dishes, changing quantities, and totals in naira. *Coming soon.*
- [[desktop/frameworks/electron/15-payments-at-the-counter|15 — Payments at the Counter]]: cash, transfer and card, and marking an order paid through the Mama Put API. *Coming soon.*
- [[desktop/frameworks/electron/16-printing-receipts|16 — Printing Receipts]]: a receipt layout, the print dialog, and printing straight to a receipt printer. *Coming soon.*
- [[desktop/frameworks/electron/17-the-kitchen-screen-live|17 — The Kitchen Screen, Live]]: a second window for the kitchen that shows new orders as they arrive. *Coming soon.*
- [[desktop/frameworks/electron/18-notifications|18 — Notifications]]: telling the cashier when an online order comes in or a sync fails, without getting in the way. *Coming soon.*

### Part 4: quality

- [[desktop/frameworks/electron/19-accessibility|19 — Accessibility]]: the till with a screen reader and with only a keyboard, contrast, and text size. *Coming soon.*
- [[desktop/frameworks/electron/20-themes-dark-mode-and-high-dpi|20 — Themes, Dark Mode and High-DPI]]: light and dark mode, sharp drawing on any screen, and the kitchen window on a second monitor. *Coming soon.*
- [[desktop/frameworks/electron/21-security|21 — Security]]: what the till must never trust, safe content in the window, and keeping secrets in the keychain. *Coming soon.*
- [[desktop/frameworks/electron/22-testing-1|22 — Testing 1: The Logic]]: unit tests for totals, the queue and syncing, with no window open. *Coming soon.*
- [[desktop/frameworks/electron/23-testing-2|23 — Testing 2: Clicking Through the Real App]]: tests that drive the real windows, and running them on every platform. *Coming soon.*
- [[desktop/frameworks/electron/24-performance-and-size|24 — Performance and Size]]: how fast the till starts, how much memory it uses, and how big the download is. *Coming soon.*
- [[desktop/frameworks/electron/25-logs-and-crash-reports|25 — Logs and Crash Reports]]: logs the owner can send you, and crash reports with permission. *Coming soon.*

### Part 5: shipping

- [[desktop/frameworks/electron/26-packaging-and-installers|26 — Packaging and Installers]]: installers for Windows, macOS and Linux. *Coming soon.*
- [[desktop/frameworks/electron/27-code-signing|27 — Code Signing]]: signing the till for Windows and macOS, and notarisation. *Coming soon.*
- [[desktop/frameworks/electron/28-auto-update|28 — Auto-Update]]: the till updating itself safely, and rolling back a bad version. *Coming soon.*
- [[desktop/frameworks/electron/29-ci-builds-for-every-platform|29 — CI Builds for Every Platform]]: one pipeline that builds, signs and releases the till for all three systems. *Coming soon.*

## Related
- [[desktop/frameworks/tauri/index|Tauri]] — the lighter alternative
- [[desktop/frameworks/index|Desktop frameworks]] · [[backend/frameworks/node/index|Node runtime]]

## About this subject

- **Level:** intermediate.
- **Sources:** the Electron documentation.
- **Not covered yet:** lessons 01–29 are still Coming soon.
