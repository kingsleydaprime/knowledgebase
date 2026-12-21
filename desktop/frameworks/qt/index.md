# Qt (C++ Desktop)

**Qt is a mature C++ toolkit for cross-platform desktop apps with real native widgets; it is also excellent from Python.**

## The shape

Two UI models, and you choose one:

**QtWidgets** — classic desktop controls. Ideal for tool-shaped, information-dense applications.
**QML / Qt Quick** — declarative, animated, GPU-accelerated. Better for touch, embedded HMI and modern-feeling UI.

```python
# PySide6 — Qt from Python
from PySide6.QtWidgets import QApplication, QPushButton
app = QApplication([])
btn = QPushButton("Click me")
btn.clicked.connect(lambda: print("clicked"))    # signals and slots
btn.show()
app.exec()
```

## The things to know

**Signals and slots** are Qt's event system and its most-copied idea — a decoupled observer pattern with type checking, predating most of what web frameworks reinvented.

**Licensing needs actual attention.** Qt is dual-licensed: **LGPLv3** (free, but you must allow users to relink — practically, dynamic linking) or **commercial** (paid, permits static linking and removes obligations). **Check this before building a product on it**, not after → [[systems-engineering/08-trade-studies|trade studies]].

**Python bindings are first-class.** **PySide6** is the official one (LGPL); **PyQt6** is third-party (GPL or commercial). For a Python developer wanting a genuinely native desktop app, this is the strongest option → [[languages/06-python/index|Python]].

**It's much more than a GUI toolkit** — networking, threading, serialisation, SQL, testing. Closer to a platform, which is a strength and a commitment.

**Heavily used in embedded and industrial HMI**, where a native-feeling UI on constrained hardware matters and Electron is not an option → [[hardware/index|hardware]].

## What you'll build

**Mama Put Till**, the counter app for the roadside food seller from [[backend/frameworks/index|the backend frameworks]]: it takes orders with no internet, prints receipts, shows the kitchen new orders live, and syncs to the Mama Put API when the connection comes back. Every desktop framework builds it in the same order, so they compare.

## Lessons

### Getting set up

- [[desktop/frameworks/qt/00-introduction|00 — Introduction to Qt]]: what this subject is about and what you will be learning in it.
- [[desktop/frameworks/qt/01-installing-and-setting-up-qt|01 — Installing and Setting Up Qt]]: the language and tools Qt needs, an editor, and the `mama-put-till` project, with a check that an empty window opens. *Coming soon.*

### Part 1: the first window

- [[desktop/frameworks/qt/02-your-first-qt-app|02 — Your First Qt App]]: what Qt is, how it draws the screen, and following one click from the mouse to the code and back. *Coming soon.*
- [[desktop/frameworks/qt/03-windows-and-layout|03 — Windows and Layout]]: the till's main window, a layout that fits a small counter screen, and remembering the window's size. *Coming soon.*
- [[desktop/frameworks/qt/04-input-focus-and-shortcuts|04 — Input, Focus and Shortcuts]]: a keyboard-first till: focus, tab order and shortcuts for the busy lunch hour. *Coming soon.*
- [[desktop/frameworks/qt/05-menus-and-the-tray|05 — Menus and the Tray]]: the till's menus on each platform, and a tray icon that shows when orders are waiting to sync. *Coming soon.*
- [[desktop/frameworks/qt/06-structuring-the-app|06 — Structuring the App]]: where the UI, the logic and the data each live, and keeping them apart so they can be tested. *Coming soon.*

### Part 2: the till's insides

- [[desktop/frameworks/qt/07-state-and-data-flow|07 — State and Data Flow]]: the current order, the menu and the queue as state, and one way for changes to reach the screen. *Coming soon.*
- [[desktop/frameworks/qt/08-processes-threads-and-ipc|08 — Processes, Threads and IPC]]: how Qt splits the app, sending messages across the split, and slow work off the UI thread. *Coming soon.*
- [[desktop/frameworks/qt/09-local-data-with-sqlite|09 — Local Data with SQLite]]: the till's own database, migrations on the counter's machine, and today's orders kept safe. *Coming soon.*
- [[desktop/frameworks/qt/10-settings-and-files|10 — Settings and Files]]: the till's settings, the right folders on each platform, and the logs. *Coming soon.*
- [[desktop/frameworks/qt/11-talking-to-the-mama-put-api|11 — Talking to the Mama Put API]]: logging in the cashier, calling the Mama Put API, and keeping the token in the system's keychain. *Coming soon.*
- [[desktop/frameworks/qt/12-offline-orders-1|12 — Offline Orders 1: The Queue]]: taking orders with no internet, a queue saved to disk, and sending it when the connection returns. *Coming soon.*
- [[desktop/frameworks/qt/13-offline-orders-2|13 — Offline Orders 2: Conflicts and Retries]]: idempotency keys so nothing is sent twice, a dish that sold out while offline, and showing the cashier what failed. *Coming soon.*

### Part 3: the counter

- [[desktop/frameworks/qt/14-taking-an-order|14 — Taking an Order]]: the order screen: picking dishes, changing quantities, and totals in naira. *Coming soon.*
- [[desktop/frameworks/qt/15-payments-at-the-counter|15 — Payments at the Counter]]: cash, transfer and card, and marking an order paid through the Mama Put API. *Coming soon.*
- [[desktop/frameworks/qt/16-printing-receipts|16 — Printing Receipts]]: a receipt layout, the print dialog, and printing straight to a receipt printer. *Coming soon.*
- [[desktop/frameworks/qt/17-the-kitchen-screen-live|17 — The Kitchen Screen, Live]]: a second window for the kitchen that shows new orders as they arrive. *Coming soon.*
- [[desktop/frameworks/qt/18-notifications|18 — Notifications]]: telling the cashier when an online order comes in or a sync fails, without getting in the way. *Coming soon.*

### Part 4: quality

- [[desktop/frameworks/qt/19-accessibility|19 — Accessibility]]: the till with a screen reader and with only a keyboard, contrast, and text size. *Coming soon.*
- [[desktop/frameworks/qt/20-themes-dark-mode-and-high-dpi|20 — Themes, Dark Mode and High-DPI]]: light and dark mode, sharp drawing on any screen, and the kitchen window on a second monitor. *Coming soon.*
- [[desktop/frameworks/qt/21-security|21 — Security]]: what the till must never trust, safe content in the window, and keeping secrets in the keychain. *Coming soon.*
- [[desktop/frameworks/qt/22-testing-1|22 — Testing 1: The Logic]]: unit tests for totals, the queue and syncing, with no window open. *Coming soon.*
- [[desktop/frameworks/qt/23-testing-2|23 — Testing 2: Clicking Through the Real App]]: tests that drive the real windows, and running them on every platform. *Coming soon.*
- [[desktop/frameworks/qt/24-performance-and-size|24 — Performance and Size]]: how fast the till starts, how much memory it uses, and how big the download is. *Coming soon.*
- [[desktop/frameworks/qt/25-logs-and-crash-reports|25 — Logs and Crash Reports]]: logs the owner can send you, and crash reports with permission. *Coming soon.*

### Part 5: shipping

- [[desktop/frameworks/qt/26-packaging-and-installers|26 — Packaging and Installers]]: installers for Windows, macOS and Linux. *Coming soon.*
- [[desktop/frameworks/qt/27-code-signing|27 — Code Signing]]: signing the till for Windows and macOS, and notarisation. *Coming soon.*
- [[desktop/frameworks/qt/28-auto-update|28 — Auto-Update]]: the till updating itself safely, and rolling back a bad version. *Coming soon.*
- [[desktop/frameworks/qt/29-ci-builds-for-every-platform|29 — CI Builds for Every Platform]]: one pipeline that builds, signs and releases the till for all three systems. *Coming soon.*

## Related
- [[desktop/frameworks/index|Desktop frameworks]] · [[languages/05-cpp/index|C++]] · [[languages/06-python/index|Python]]

## About this subject

- **Level:** intermediate to advanced.
- **Sources:** the Qt documentation.
- **Not covered yet:** lessons 01–29 are still Coming soon.
