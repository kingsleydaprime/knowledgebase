# Desktop

## What desktop development is

**Desktop development is building apps you install on a computer, like VS Code, Spotify, WhatsApp Desktop or Photoshop, rather than apps that run in a web browser.**

A desktop app is mostly the same two halves as a web app: a [[frontend/index|frontend]] (what you see) and a [[backend/index|backend]] (the logic), except both run on the user's own computer. What's genuinely different is getting it there and keeping it up to date. You're sending your app to thousands of machines you don't control, running Windows, macOS or Linux in versions you didn't choose, and you can't update them all at once like a website. You also need to sign your app so the operating system trusts it, build installers for each platform, and follow each platform's look and feel.

There are three main ways to build one: put a web page inside an app window (Electron, Tauri), use each operating system's own buttons and menus, or draw everything yourself (Qt and others).

## What you'll be able to do

By the end you will be able to:
- explain how desktop apps differ from websites, and what's harder;
- choose between the main ways of building one, including the honest case for and against Electron;
- explain how a desktop app splits into a display part and a logic part, and why that split is a security boundary;
- explain what it takes to ship: signing, installers, stores and automatic updates.

## What you'll build

The core lessons explain each idea on its own. Each [[desktop/frameworks/index|framework subject]] then builds **Mama Put Till**: the counter app for the roadside food seller whose backend you build in [[backend/frameworks/index|the backend frameworks]]. It takes orders with no internet, prints receipts, shows the kitchen new orders live, and syncs to the Mama Put API when the connection comes back. Every framework builds it in the same order, so they compare.

**Before you start:** some [[frontend/index|frontend]] and [[backend/index|backend]] experience, since a desktop app is both in one.

## Lessons

### Part 1: how a desktop app works

- [[desktop/01-what-desktop-development-is|01 — What Desktop Development Is]]: how it differs from the web, the three ways to build, the fair version of the Electron memory argument, and how to choose.
- [[desktop/02-how-a-desktop-app-runs|02 — How a Desktop App Runs]]: the operating system starting your app, the event loop, the one UI thread, and why a slow click handler freezes the whole window. *Coming soon.*
- [[desktop/03-windows-views-and-layout|03 — Windows, Views and Layout]]: windows and their sizes, a tree of views, layouts that grow and shrink, and remembering where the user put the window. *Coming soon.*
- [[desktop/04-input-focus-and-keyboard|04 — Input, Focus and the Keyboard]]: mouse and keyboard events, which view has focus, tab order, and shortcuts that follow each platform's habits. *Coming soon.*
- [[desktop/05-menus-tray-and-shortcuts|05 — Menus, the Tray and Global Shortcuts]]: the menu bar on macOS against menus in the window on Windows and Linux, context menus, a tray icon, and shortcuts that work from anywhere. *Coming soon.*
- [[desktop/06-dialogs-and-notifications|06 — Dialogs and Notifications]]: open and save dialogs, message boxes, and system notifications, and when each one annoys people. *Coming soon.*

### Part 2: the app's insides

- [[desktop/07-processes-and-ipc|07 — Processes and IPC]]: why many desktop apps are more than one process, sending messages between them, and keeping each message small and checked. *Coming soon.*
- [[desktop/08-threads-and-a-responsive-ui|08 — Threads and a Responsive UI]]: moving slow work off the UI thread, sending results back safely, and showing progress and cancelling. *Coming soon.*
- [[desktop/09-files-and-app-folders|09 — Files and Where Apps Keep Things]]: the file system, each platform's folders for settings, data, caches and logs, and paths that work on every system. *Coming soon.*
- [[desktop/10-settings-and-preferences|10 — Settings and Preferences]]: storing what the user chose, defaults, a preferences window, and moving settings forward when the app updates. *Coming soon.*
- [[desktop/11-local-data-with-sqlite|11 — Local Data with SQLite]]: a database inside the app, migrations that run on the user's machine, and backups. *Coming soon.*
- [[desktop/12-working-offline-and-syncing|12 — Working Offline and Syncing]]: saving work with no internet, a queue of changes to send later, and what to do when the server disagrees. *Coming soon.*
- [[desktop/13-talking-to-a-server|13 — Talking to a Server]]: calling an API from the app, logging in without storing passwords, and keeping tokens in the system's keychain. *Coming soon.*

### Part 3: the machine around the app

- [[desktop/14-native-apis-and-permissions|14 — Native APIs and Permissions]]: reaching the camera, microphone, location and files, and asking the user for permission on each platform. *Coming soon.*
- [[desktop/15-printing|15 — Printing]]: the print dialog, page layout, and printing straight to a receipt printer. *Coming soon.*
- [[desktop/16-hardware-serial-and-usb|16 — Hardware: Serial Ports and USB]]: talking to devices like scales, scanners and cash drawers through serial ports and USB. *Coming soon.*
- [[desktop/17-clipboard-and-drag-and-drop|17 — Clipboard and Drag and Drop]]: copying and pasting text, images and files, and dragging things into and out of the app. *Coming soon.*

### Part 4: quality

- [[desktop/18-accessibility|18 — Accessibility]]: screen readers, keyboard-only use, contrast and text size, and checking your app with the platform's own tools. *Coming soon.*
- [[desktop/19-themes-dark-mode-and-high-dpi|19 — Themes, Dark Mode and High-DPI Screens]]: following the system's light and dark mode, sharp drawing on high-DPI screens, and more than one monitor. *Coming soon.*
- [[desktop/20-languages-and-regions|20 — Languages and Regions]]: translating the app, dates, numbers and money in the user's format, and right-to-left languages. *Coming soon.*
- [[desktop/21-security-on-the-desktop|21 — Security on the Desktop]]: why the user's machine is not a safe place, untrusted content in the app, safe updates, and keeping secrets in the keychain. *Coming soon.*
- [[desktop/22-testing-desktop-apps|22 — Testing Desktop Apps]]: unit tests for the logic, tests that click through the real windows, and testing on every platform. *Coming soon.*
- [[desktop/23-performance-startup-memory-and-size|23 — Performance: Startup, Memory and Size]]: how fast the first window appears, how much memory the app holds, and how big the download is. *Coming soon.*
- [[desktop/24-logs-and-crash-reports|24 — Logs and Crash Reports]]: logs on the user's machine, crash reports sent home with permission, and finding a bug you can't reproduce. *Coming soon.*

### Part 5: shipping

- [[desktop/25-packaging-and-installers|25 — Packaging and Installers]]: turning the app into an installer for Windows, a disk image for macOS, and packages for Linux. *Coming soon.*
- [[desktop/26-code-signing-and-notarisation|26 — Code Signing and Notarisation]]: why the operating system warns about unsigned apps, certificates for Windows and macOS, and Apple's notarisation. *Coming soon.*
- [[desktop/27-auto-update|27 — Auto-Update]]: checking for a new version, downloading it safely, signed updates, and rolling back a bad release. *Coming soon.*
- [[desktop/28-app-stores-and-distribution|28 — App Stores and Distribution]]: the Microsoft Store, the Mac App Store, Flathub and Snap, against shipping from your own website. *Coming soon.*
- [[desktop/29-choosing-a-stack|29 — Choosing a Stack]]: Electron, Tauri, Qt, .NET and each platform's own tools side by side, and how to choose for a real project. *Coming soon.*
**The frameworks:** [[desktop/frameworks/electron/index|Electron]], [[desktop/frameworks/tauri/index|Tauri]], [[desktop/frameworks/qt/index|Qt]], [[desktop/frameworks/dotnet/index|.NET]] and [[desktop/frameworks/native/index|each platform's own tools]].

## Practice

**Ship one tiny Tauri app to Windows, macOS and Linux.** Not for the app, but for the pipeline: build it, sign it, and install it on a computer that isn't yours. Then release version 2 and make the automatic update work from version 1. That teaches most of this section.

## Key ideas to remember

1. **You can't update everyone at once.** Build automatic updates in from the start. → [[desktop/01-what-desktop-development-is|01]]
2. **Getting the app onto people's machines is often more work than the features.** → [[desktop/01-what-desktop-development-is|01]]
3. **Apps that ignore a platform's conventions feel cheap,** even when users can't say why. → [[desktop/01-what-desktop-development-is|01]]
4. **In Electron, security settings are off unless you turn them on.** → [[desktop/frameworks/electron/index|Electron]]
5. **Check Qt's licence before building a product on it.** → [[desktop/frameworks/qt/index|Qt]]

## Related

- [[frontend/index|Frontend]] and [[backend/index|Backend]]: the two halves of a desktop app.
- [[mobile/index|Mobile]]: the same "one app or several?" question, for phones.
- [[devops/05-ci-cd/index|CI/CD]]: building, signing and releasing automatically for three platforms.
- [[databases/index|Databases]]: SQLite is the usual local store.

---

## About this section

- **Size:** 1 written lesson and 28 planned ones (Coming soon), set up on 2026-12-10; the first note, the frameworks overview and the 5 framework outlines were written in August 2026. It's deliberately small, because most of a desktop app is covered by the frontend and backend courses.
- **Where it came from:** reference sources. The author hasn't shipped a desktop app, so the material on signing, installers and updates is the part to trust least.
- **Not written yet:** everything after lesson 01, including packaging, signing and notarisation, updates, app stores, menus, tray icons and shortcuts, offline syncing and accessibility, which all have planned lessons now.
